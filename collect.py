"""Hourly collector for the Job Matcher website (runs on GitHub Actions).

Reads new OnlineJobs.ph postings politely (one request every 5 s, the site's
robots.txt crawl delay) and keeps the last 3 days in docs/jobs.json, which the
website loads. Nothing about visitors is stored here.
"""
import json
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote_plus

import requests
from bs4 import BeautifulSoup

BASE = "https://www.onlinejobs.ph"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120 Safari/537.36 (job-matcher hourly collector; respects crawl-delay)",
    "Accept-Language": "en-US,en;q=0.9",
}
OUT = Path(__file__).resolve().parent / "docs" / "jobs.json"
KEEP_HOURS = 72
DELAY = 5.0
MAX_DETAILS = 150          # newest unread posts read before rechecking older ones
MAX_MINUTES = 40           # stop early so a run never overlaps the next one
GONE = "GONE"              # the job page says the post was deleted or closed
CLOSED_TITLE = re.compile(r"^\W*(?:closed|filled|position filled|no longer (?:hiring|accepting|available)|hiring closed|job closed)\b(?=\s+[-–—:|!.*]|[–—:|!.*]|\s*$)"
                          r"|[\[(]\s*(?:closed|filled|no longer (?:hiring|accepting))\s*[\])]"
                          r"|\b(?:closed|filled)\W*$", re.I)
BACKFILL = ["virtual assistant", "customer service", "social media", "data entry", "bookkeeping",
            "sales", "appointment setter", "graphic design", "video editor", "web developer",
            "seo", "email marketing", "project manager", "content writer", "lead generation"]

session = requests.Session()
session.headers.update(HEADERS)
_last = [0.0]
started = time.time()


def get(url):
    wait = DELAY - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    for attempt in range(3):
        try:
            r = session.get(url, timeout=30)
            _last[0] = time.time()
            if r.status_code in (403, 429) or r.status_code >= 500:
                print(f"  {r.status_code} for {url}", flush=True)
                if r.status_code == 403:
                    return None
                time.sleep(30 * (attempt + 1))
                continue
            if r.status_code in (404, 410):
                return GONE
            r.raise_for_status()
            if "Job No Longer Posted" in r.text or "Job Unavailable" in r.text:
                return GONE
            return r.text
        except requests.RequestException as e:
            _last[0] = time.time()
            print(f"  request failed: {e}", flush=True)
            time.sleep(10)
    return None


def _utc(value):
    try:
        return datetime.strptime(value.strip(), "%Y-%m-%d %H:%M:%S")
    except (AttributeError, ValueError):
        return None


def _desc_text(el):
    """Description text with line breaks only where the post has them (not around bold/links)."""
    if not el:
        return ""
    for br in el.find_all("br"):
        br.replace_with("\n")
    for block in el.find_all(["p", "div", "li", "h1", "h2", "h3", "h4", "tr"]):
        block.insert_after("\n")
    return re.sub(r"\n{3,}", "\n\n", el.get_text("")).strip()


def _text(el):
    return el.get_text(" ", strip=True) if el else ""


def parse_search(html):
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for box in soup.select("div.jobpost-cat-box"):
        a = box.find_parent("a", href=True)
        if not a or "/jobseekers/job/" not in a["href"]:
            continue
        h4 = box.find("h4")
        badge = h4.find("span", class_="badge") if h4 else None
        job_type = _text(badge)
        if badge:
            badge.extract()
        posted = box.find("p", attrs={"data-temp": True})
        rate = box.select_one("dd.col")
        snippet = box.select_one("div.desc")
        if snippet:
            for more in snippet.find_all("a"):
                more.extract()
        out.append({
            "description": _text(snippet),
            "url": BASE + a["href"] if a["href"].startswith("/") else a["href"],
            "title": _text(h4),
            "type": job_type,
            "posted": posted["data-temp"] if posted else "",  # Philippine time
            "posted_utc": _utc(posted.get("data-temp-2")) if posted else None,
            "salary": _text(rate),
            "tags": [_text(t) for t in box.select(".job-tag a.badge")],
        })
    return out


def parse_job(html):
    soup = BeautifulSoup(html, "html.parser")
    title = _text(soup.find("h1")) or (soup.title.string.split(" - ")[0] if soup.title else "")
    title = re.sub(r"\s+\d{5,}$", "", title)
    facts = {}
    for h3 in soup.find_all("h3", class_="fs-12"):
        val = h3.find_next_sibling("p")
        facts[_text(h3).upper()] = _text(val)
    desc = soup.find(id="job-description")
    return {
        "title": title,
        "type": facts.get("TYPE OF WORK", ""),
        "salary": facts.get("WAGE / SALARY", ""),
        "hours": facts.get("HOURS PER WEEK", ""),
        "updated": facts.get("DATE UPDATED", ""),
        "description": _desc_text(desc),
        "skills": [_text(a) for a in soup.select("a.card-worker-topskill")],
    }


def search_pages(keyword, max_pages, since):
    for page in range(max_pages):
        off = page * 30
        url = f"{BASE}/jobseekers/jobsearch" + (f"/{off}" if off else "") + (f"?jobkeyword={quote_plus(keyword)}" if keyword else "")
        html = get(url)
        if not html:
            return
        jobs = parse_search(html)
        if not jobs:
            return
        yield from jobs
        if len(jobs) < 30 or all(j["posted_utc"] and j["posted_utc"] < since for j in jobs[-5:]):
            return


def main():
    now = datetime.utcnow()
    since = now - timedelta(hours=KEEP_HOURS)
    try:
        old = {j["url"]: j for j in json.loads(OUT.read_text())["jobs"]}
    except (OSError, ValueError, KeyError):
        old = {}
    for j in old.values():
        j["posted_utc"] = _utc(j.get("posted_utc"))
    now_s = now.strftime("%Y-%m-%d %H:%M:%S")
    closed = 0

    def drop(j, why):
        nonlocal closed
        old.pop(j["url"], None)
        closed += 1
        print(f"  removed ({why}): {j.get('title', '')[:70]}", flush=True)

    found = 0
    keywords = [""] + (BACKFILL if len(old) < 1500 else [])
    for kw in keywords:
        pages = 12 if not kw else 2
        for s in search_pages(kw, pages, since):
            if s["posted_utc"] and s["posted_utc"] < since:
                continue
            if s["url"] not in old:
                old[s["url"]] = s
                found += 1
            old[s["url"]]["checked"] = now_s   # still listed, so still open
        if time.time() - started > MAX_MINUTES * 60 / 2:
            break
    print(f"{found} new postings found; {len(old)} in window", flush=True)
    if not old and found == 0:
        print("Nothing could be read. The site may be blocking this server.", flush=True)
        sys.exit(1)

    # Read each post: unread ones first (newest first), then the least recently
    # checked, until time runs out. A deleted post is removed from the list.
    unread = sorted((j for j in old.values() if not j.get("full")), key=lambda j: j["posted_utc"] or now, reverse=True)
    stale = sorted((j for j in old.values() if j.get("full")), key=lambda j: j.get("checked", ""))
    done = rechecked = 0
    for j in unread[:MAX_DETAILS] + stale + unread[MAX_DETAILS:]:
        if time.time() - started > MAX_MINUTES * 60:
            break
        if j.get("full") and j.get("checked", "")[:13] == now_s[:13]:
            continue
        html = get(j["url"])
        if html == GONE:
            drop(j, "post deleted")
            continue
        if not html:
            continue
        rechecked += bool(j.get("full"))
        done += not j.get("full")
        for k, v in parse_job(html).items():
            if v:
                j[k] = v
        j["full"] = True
        j["checked"] = now_s
    waiting = sum(1 for j in old.values() if not j.get("full"))
    for j in list(old.values()):
        if CLOSED_TITLE.search(j.get("title", "")):
            drop(j, "marked closed")
    print(f"read {done} new posts, rechecked {rechecked} older posts, {waiting} still waiting; removed {closed} closed posts", flush=True)

    jobs = [j for j in old.values() if not j["posted_utc"] or j["posted_utc"] >= since]
    jobs.sort(key=lambda j: j["posted_utc"] or now, reverse=True)
    for j in jobs:
        j["posted_utc"] = j["posted_utc"].strftime("%Y-%m-%d %H:%M:%S") if j["posted_utc"] else ""
        j["description"] = j.get("description", "")[:5000]
        j.pop("updated", None)
        j.pop("posted", None)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"updated": now.strftime("%Y-%m-%d %H:%M:%S"), "jobs": jobs}, separators=(",", ":")))
    print(f"saved {len(jobs)} postings", flush=True)


if __name__ == "__main__":
    main()
