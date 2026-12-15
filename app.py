"""Job Matcher for OnlineJobs.ph: website version, bundled into one file for easy hosting.

Generated from the jobmatch package. Run: python app.py
"""
import base64
import csv
import html
import json
import math
import os
import re
import requests
import secrets
import tempfile
import threading
import time
import traceback
import warnings
from bs4 import BeautifulSoup
from collections import Counter
from datetime import datetime
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote_plus

# ==================== skills ====================
SKILLS = {
    # --- Roles / job titles -------------------------------------------------
    "Virtual Assistant": {"aliases": ["virtual assistant", "va", "executive assistant", "personal assistant", "admin assistant", "administrative assistant"], "title": True},
    "Customer Service": {"aliases": ["customer service", "customer support", "csr", "client support", "help desk", "helpdesk", "chat support", "email support"], "title": True},
    "Data Entry": {"aliases": ["data entry", "data encoding", "encoder", "data encoder"], "title": True},
    "Bookkeeping": {"aliases": ["bookkeeping", "bookkeeper", "accounts payable", "accounts receivable", "reconciliation"], "title": True},
    "Accounting": {"aliases": ["accounting", "accountant", "cpa", "financial statements", "payroll"], "title": True},
    "Social Media Management": {"aliases": ["social media", "social media manager", "smm", "community management", "instagram", "facebook ads", "tiktok", "linkedin"], "title": True},
    "Content Writing": {"aliases": ["content writing", "content writer", "copywriting", "copywriter", "blog writing", "article writing", "ghostwriting", "proofreading", "editing"], "title": True},
    "SEO": {"aliases": ["seo", "search engine optimization", "on-page seo", "off-page seo", "link building", "keyword research", "ahrefs", "semrush"], "title": True},
    "Graphic Design": {"aliases": ["graphic design", "graphic designer", "photoshop", "illustrator", "canva", "indesign", "logo design", "branding"], "title": True},
    "Video Editing": {"aliases": ["video editing", "video editor", "premiere pro", "after effects", "final cut", "capcut", "davinci resolve"], "title": True},
    "Web Development": {"aliases": ["web development", "web developer", "frontend", "front-end", "backend", "back-end", "full stack", "full-stack"], "title": True},
    "WordPress": {"aliases": ["wordpress", "elementor", "woocommerce", "divi"], "title": True},
    "Shopify": {"aliases": ["shopify"], "title": True},
    "Amazon Seller": {"aliases": ["amazon seller", "amazon fba", "seller central", "amazon ppc", "amazon va"], "title": True},
    "E-commerce": {"aliases": ["e-commerce", "ecommerce", "online store", "product listing", "etsy", "ebay"], "title": True},
    "Lead Generation": {"aliases": ["lead generation", "lead gen", "prospecting", "apollo", "sales navigator", "list building"], "title": True},
    "Cold Calling": {"aliases": ["cold calling", "cold caller", "appointment setting", "appointment setter", "telemarketing", "outbound calls", "dialer"], "title": True},
    "Sales": {"aliases": ["sales", "sales representative", "closer", "business development", "account executive"], "title": True},
    "Project Management": {"aliases": ["project management", "project manager", "project coordinator", "operations manager", "asana", "trello", "clickup", "monday.com", "jira"], "title": True},
    "Email Marketing": {"aliases": ["email marketing", "mailchimp", "klaviyo", "activecampaign", "convertkit", "newsletter", "email campaigns"], "title": True},
    "Digital Marketing": {"aliases": ["digital marketing", "online marketing", "marketing specialist", "google ads", "ppc", "meta ads", "paid ads", "media buying"], "title": True},
    "Real Estate VA": {"aliases": ["real estate", "realtor", "property management", "transaction coordinator", "mls", "skip tracing"], "title": True},
    "Medical VA": {"aliases": ["medical virtual assistant", "medical billing", "medical coding", "medical scribe", "hipaa", "ehr", "emr", "insurance verification", "prior authorization"], "title": True},
    "Recruitment": {"aliases": ["recruitment", "recruiter", "talent acquisition", "sourcing", "hr assistant", "human resources", "onboarding"], "title": True},
    "Technical Support": {"aliases": ["technical support", "tech support", "it support", "troubleshooting"], "title": True},
    "Software Development": {"aliases": ["software developer", "software engineer", "programmer", "developer"], "title": True},
    "Mobile Development": {"aliases": ["mobile development", "android", "ios", "flutter", "react native", "swift", "kotlin"], "title": True},
    "Data Analysis": {"aliases": ["data analysis", "data analyst", "power bi", "tableau", "looker studio", "analytics", "reporting dashboards"], "title": True},
    "Automation": {"aliases": ["automation", "zapier", "make.com", "integromat", "n8n", "workflow automation"], "title": True},
    "GoHighLevel": {"aliases": ["gohighlevel", "go high level", "ghl"], "title": True},
    "Transcription": {"aliases": ["transcription", "transcriptionist"], "title": True},
    "Research": {"aliases": ["research", "web research", "market research", "online research"], "title": True},
    "Podcast / Audio Editing": {"aliases": ["podcast", "audio editing", "audacity", "adobe audition"], "title": True},
    "UI/UX Design": {"aliases": ["ui/ux", "ui ux", "ux design", "ui design", "figma", "adobe xd", "wireframe", "prototyping"], "title": True},
    "AI Tools": {"aliases": ["chatgpt", "ai tools", "prompt engineering", "claude", "midjourney", "openai", "generative ai", "llm"], "title": True},
    # --- Tools / technical --------------------------------------------------
    "Microsoft Excel": {"aliases": ["excel", "microsoft excel", "ms excel", "vlookup", "pivot table", "pivot tables", "xlookup"]},
    "Google Workspace": {"aliases": ["google sheets", "google docs", "google workspace", "g suite", "gsuite", "google drive", "google calendar"]},
    "Microsoft Office": {"aliases": ["microsoft office", "ms office", "word", "powerpoint", "outlook", "microsoft 365", "office 365"]},
    "QuickBooks": {"aliases": ["quickbooks", "qbo", "quickbooks online"]},
    "Xero": {"aliases": ["xero"]},
    "HubSpot": {"aliases": ["hubspot"]},
    "Salesforce": {"aliases": ["salesforce"]},
    "CRM": {"aliases": ["crm", "pipedrive", "zoho", "close.com", "keap", "infusionsoft"]},
    "Zendesk / Ticketing": {"aliases": ["zendesk", "freshdesk", "gorgias", "intercom", "ticketing"]},
    "Slack": {"aliases": ["slack"]},
    "Calendar Management": {"aliases": ["calendar management", "scheduling", "appointment scheduling", "calendly"]},
    "Email Management": {"aliases": ["email management", "inbox management", "inbox zero"]},
    "HTML/CSS": {"aliases": ["html", "css", "html5", "css3", "tailwind", "bootstrap"]},
    "JavaScript": {"aliases": ["javascript", "js", "typescript", "node.js", "nodejs", "jquery"]},
    "React": {"aliases": ["react", "react.js", "reactjs", "next.js", "nextjs"]},
    "Vue / Angular": {"aliases": ["vue", "vue.js", "angular"]},
    "PHP / Laravel": {"aliases": ["php", "laravel", "codeigniter"]},
    "Python": {"aliases": ["python", "django", "flask", "fastapi", "pandas"]},
    "SQL / Databases": {"aliases": ["sql", "mysql", "postgresql", "postgres", "mongodb", "database"]},
    "Cloud / DevOps": {"aliases": ["aws", "azure", "gcp", "docker", "kubernetes", "devops", "ci/cd"]},
    "API Integration": {"aliases": ["api", "rest api", "apis", "webhooks", "integration"]},
    "Google Analytics": {"aliases": ["google analytics", "ga4", "google tag manager", "gtm"]},
    "Funnels / Landing Pages": {"aliases": ["clickfunnels", "landing page", "landing pages", "sales funnel", "funnels", "kajabi", "kartra"]},
    # --- Soft skills / language --------------------------------------------
    "English Communication": {"aliases": ["english", "excellent english", "fluent english", "communication skills", "written communication", "verbal communication"]},
    "Time Management": {"aliases": ["time management", "multitasking", "detail-oriented", "detail oriented", "organized"]},
    "Leadership": {"aliases": ["team lead", "team leader", "leadership", "supervisor", "manager"]},
}

_PATTERNS = {
    name: re.compile(
        r"(?<![a-z0-9])(" + "|".join(re.escape(a) for a in sorted(info["aliases"], key=len, reverse=True)) + r")(?![a-z0-9])",
        re.I,
    )
    for name, info in SKILLS.items()
}

# Aliases that are too ambiguous to count on their own in free text
# ("word", "api", "va", "manager"...) need to appear at least twice.
_WEAK = {"va", "word", "api", "integration", "manager", "organized", "english", "developer", "sales", "research", "js", "ios", "claude", "analytics", "database", "ticketing", "scheduling", "editing"}


def find_skills(text):
    """Return canonical skill names found in text, most-mentioned first."""
    found = []
    for name, pat in _PATTERNS.items():
        hits = [m.group(1).lower() for m in pat.finditer(text)]
        strong = [h for h in hits if h not in _WEAK]
        if strong or len(hits) >= 2:
            found.append((len(hits), name))
    found.sort(key=lambda x: -x[0])
    return [n for _, n in found]


def canonical(tag):
    """Map a site tag like 'Email Marketing' onto our vocabulary, if possible."""
    t = tag.lower().strip()
    for name, info in SKILLS.items():
        if t == name.lower() or t in info["aliases"]:
            return name
    hits = find_skills(tag)
    return hits[0] if hits else None


# ==================== resume ====================
def read_resume(path):
    p = Path(path)
    ext = p.suffix.lower()
    if ext == ".pdf":
        from pypdf import PdfReader
        text = "\n".join((page.extract_text() or "") for page in PdfReader(str(p)).pages)
    elif ext == ".docx":
        import docx
        d = docx.Document(str(p))
        parts = [para.text for para in d.paragraphs]
        for table in d.tables:
            for row in table.rows:
                parts.extend(cell.text for cell in row.cells)
        text = "\n".join(parts)
    else:
        text = p.read_text(encoding="utf-8", errors="ignore")
    if not text.strip():
        raise ValueError(
            f"No text could be read from {p.name}. If it's a scanned PDF, "
            "save it as DOCX/TXT or run OCR first."
        )
    return text


def resume_profile(text):
    """Return the resume's skills and a few search keywords derived from them."""
    skills = find_skills(text)
    # Years of experience, if stated ("5 years", "3+ yrs")
    years = [int(y) for y in re.findall(r"(\d{1,2})\s*\+?\s*(?:years?|yrs?)", text, re.I)]
    # Suggested search keywords: job-title-like skills first, then the rest
    titles = [s for s in skills if SKILLS[s].get("title")]
    others = [s for s in skills if not SKILLS[s].get("title")]
    return {
        "skills": skills,
        "years_experience": max(years) if years else None,
        "suggested_keywords": (titles + others)[:6],
    }


# ==================== matcher ====================
STOP = set("""a about above after again against all am an and any are as at be because been before being below
between both but by can could did do does doing down during each few for from further had has have having he her
here hers herself him himself his how i if in into is it its itself just me more most my myself no nor not now of
off on once only or other our ours ourselves out over own same she should so some such than that the their theirs
them themselves then there these they this those through to too under until up very was we were what when where
which while who whom why will with would you your yours yourself yourselves also must able work job role team
looking hire hiring apply applicant applicants candidate candidates position please well including etc us per hour
hours week weekly month monthly salary rate time full part based long term one new need needs required requirements
strong experience years year plus help ensure within across using use ideal day days get make""".split())

# Soft skills nearly every posting mentions; they count less so they don't drown out real gaps.
SOFT = {"English Communication", "Time Management", "Leadership"}

WEIGHTS = {"skills": 0.55, "text": 0.30, "title": 0.15}


def tokenize(text):
    return [t for t in re.findall(r"[a-z][a-z0-9+#.\-]{1,}", text.lower()) if t not in STOP]


class Matcher:
    def __init__(self, resume_text, resume_skills):
        self.resume_text = resume_text
        self.resume_lower = resume_text.lower()
        self.resume_skills = set(resume_skills)
        self.resume_tokens = Counter(tokenize(resume_text))
        self.df = Counter()
        self.n_docs = 1
        self.df.update(set(self.resume_tokens))

    def fit(self, jobs):
        """Learn word rarity (IDF) from all scraped job descriptions."""
        for j in jobs:
            self.df.update(set(tokenize(j["title"] + " " + j["description"])))
            self.n_docs += 1

    def _tfidf(self, counts):
        return {t: (1 + math.log(c)) * math.log((1 + self.n_docs) / (1 + self.df[t])) for t, c in counts.items()}

    def _cosine(self, job_text):
        a = self._tfidf(self.resume_tokens)
        b = self._tfidf(Counter(tokenize(job_text)))
        dot = sum(v * b.get(k, 0) for k, v in a.items())
        na = math.sqrt(sum(v * v for v in a.values()))
        nb = math.sqrt(sum(v * v for v in b.values()))
        return dot / (na * nb) if na and nb else 0.0

    def _has(self, tag):
        """Does the resume cover a site skill tag? Returns 1, 0.5 (partial) or 0."""
        canon = canonical(tag)
        if canon and canon in self.resume_skills:
            return 1.0
        words = [w for w in tokenize(tag) if len(w) > 2]
        if not words:
            return 0.0
        if tag.lower() in self.resume_lower:
            return 1.0
        present = sum(1 for w in words if re.search(r"(?<![a-z])" + re.escape(w), self.resume_lower))
        if present == len(words):
            return 0.75
        return 0.5 if present / len(words) >= 0.5 else 0.0

    def score(self, job):
        required = {}  # display name -> weight
        for tag in job.get("skills") or job.get("tags") or []:
            required[tag] = 2.0
        for s in find_skills(job["title"] + "\n" + job["description"]):
            if s not in required and canonical(s) not in {canonical(t) for t in required}:
                required[s] = 0.4 if s in SOFT else 1.0

        matched, partial, missing = [], [], []
        got = total = 0.0
        for name, w in required.items():
            h = 1.0 if name in self.resume_skills else self._has(name)
            got += h * w
            total += w
            (matched if h >= 0.75 else partial if h > 0 else missing).append(name)
        skill_score = got / total if total else 0.0

        sim = self._cosine(job["title"] + " " + job["title"] + " " + job["description"])
        text_score = min(sim / 0.25, 1.0)  # cosine of ~0.25+ is already a very close match

        title_skills = set(find_skills(job["title"]))
        title_score = 1.0 if title_skills & self.resume_skills else 0.0

        total_score = 100 * (WEIGHTS["skills"] * skill_score + WEIGHTS["text"] * text_score + WEIGHTS["title"] * title_score)
        label = "Strong match" if total_score >= 65 else "Close match" if total_score >= 45 else "Weak match"
        return {
            "score": round(total_score, 1),
            "label": label,
            "skill_score": round(skill_score * 100),
            "text_score": round(text_score * 100),
            "title_fit": bool(title_score),
            "matched": matched,
            "partial": partial,
            "missing": missing,
        }


# ==================== coverletter ====================
# Phrases that are almost always an application instruction, wherever they appear.
STRONG = re.compile(
    r"subject line|in (?:the|your) subject|start your (?:application|message|email|reply|cover letter)"
    r"|begin your (?:application|message|email)|first (?:line|word)s? of your"
    r"|(?:include|use|type|write|mention|put) the (?:word|phrase|code)s?\b|code ?word|secret word|keyword .{0,20}application"
    r"|so (?:we|i) know you(?:'ve| have)? read|if you(?:'ve| have) read this|read (?:the|this) (?:whole|full|entire) (?:post|ad|job)"
    r"|(?:won't|will not|wont) (?:be )?(?:open|read|consider)|not be (?:considered|read|reviewed)|automatically (?:rejected|disqualified|ignored)"
    r"|\bloom\b|screening questions?|answer (?:the|these|this|following)",
    re.I,
)
# Weaker hints that only count inside a "How to apply" section.
APPLY_HEADING = re.compile(r"how to apply|to apply|application (?:process|instructions|requirements)|when (?:you )?apply|apply(?:ing)? (?:now|here|below)", re.I)
WEAK = re.compile(r"\bvideo\b|voice (?:note|recording|message)|record (?:a|yourself)|portfolio|sample|resume|\bcv\b|attach|send|include|link|questions?|\?$", re.I)


def _lines(text):
    # Re-join lines the site split around bold/links: a line that starts in lowercase
    # or with a quote/punctuation, or follows a line without end punctuation, continues it.
    merged = []
    for raw in text.splitlines():
        raw = raw.strip(" -•*\t>")
        if not raw:
            continue
        if merged and (re.match(r"[a-z0-9\"“'”.,)]", raw) or not re.search(r"[.!?:]$", merged[-1]) and re.match(r"[a-z\"“]", raw)):
            merged[-1] += " " + raw
        else:
            merged.append(raw)
    parts = []
    for raw in merged:
        parts.extend(s.strip() for s in re.split(r"(?<=[.!])\s+(?=[A-Z])", raw) if s.strip())
    return parts


def find_instructions(description):
    """Return the sentences where the employer says how to apply."""
    found, in_apply = [], False
    for line in _lines(description):
        if APPLY_HEADING.search(line):
            in_apply = True
        if STRONG.search(line) or (in_apply and WEAK.search(line) and len(line) < 300):
            line = re.sub(r"\s+\d{1,2}\.$", "", line)  # drop a dangling list number from the next item
            if line not in found and len(line) > 8:
                found.append(line)
    return found[:8]


def _name(resume_text):
    for line in resume_text.splitlines():
        line = line.strip()
        if not line:
            continue
        if len(line.split()) <= 4 and not re.search(r"[\d@:/|]", line):
            return line.title() if line.isupper() else line
        break
    return "[Your Name]"


def _join(items):
    items = list(items)
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def quick_draft(resume_text, profile, job, instructions=()):
    """A plain, honest starting draft. Meant to be edited, not sent as-is."""
    m = job.get("match", {})
    name = _name(resume_text)
    title = job["title"].strip()
    matched = [s for s in m.get("matched", []) if s not in ("English Communication", "Time Management")][:4]
    missing = [s for s in m.get("missing", []) if s not in ("English Communication", "Time Management", "Leadership")]
    title_skills = find_skills(title)
    roles = [s for s in title_skills if s in profile.get("skills", [])]
    years = profile.get("years_experience")
    exp = f"{years} years of experience" if years else "hands-on experience"
    role = roles[0] if roles else (profile["skills"][0] if profile.get("skills") else "remote support")

    paras = [
        f"Hi,",
        f"I'm applying for your {title} role. I have {exp} in {role.lower()}, and your post lines up closely with the work I already do.",
    ]
    if matched:
        paras.append(f"You mentioned needing {_join(matched)}. These are things I use day to day. "
                     "[Add one specific result here, e.g. \"I grew a client's Instagram by 40% in six months.\"]")
    if missing:
        paras.append(f"I haven't used {missing[0]} professionally yet, but I pick up new tools quickly "
                     "and I'm happy to learn it on my own time before starting.")
    hours = str(job.get("hours", "")).strip()
    avail = f"I can commit to {hours} hours a week" if hours[:1].isdigit() else "I'm available to start right away"
    paras.append(f"{avail}, and I'd be glad to do a short test task or call so you can see how I work.")
    paras.append(f"Thank you for your time,\n{name}")
    subject = f"Application for {title} – {name}"
    # Apply the employer's code words where we can recognise them.
    for ins in instructions:
        quoted = re.findall(r'["“\*]+([^"”\*]{2,60})["”\*]+', ins) or re.findall(
            r"(?:words?|phrase|code)\s+([A-Z][A-Z0-9][A-Z0-9 &\-]{1,40}?)\s+(?:in|at|as|to)\b", ins)
        if not quoted:
            continue
        code = re.sub(r"\(?\byour name\b\)?", name, quoted[0], flags=re.I).strip()
        wants_name = re.search(r"\bname\b", ins, re.I) and name not in code
        if re.search(r"subject", ins, re.I):
            subject = f"{code} – {name}" if wants_name else code if name in code else f"{code} – {title} – {name}"
        elif re.search(r"start|begin|first line", ins, re.I):
            paras[0] = f"{code}\n\n{paras[0]}"
    return f"Subject: {subject}\n\n" + "\n\n".join(paras)


def ai_request(resume_text, job, instructions):
    """A complete request to paste into claude.ai (free) or any AI chat."""
    m = job.get("match", {})
    must = "\n".join(f"- {i}" for i in instructions) if instructions else "- None spotted. Double-check the post yourself."
    return f"""Please write a cover letter for me to apply to this job on OnlineJobs.ph.

WHAT I NEED
- A subject line, then the message. Plain text, ready to paste into the OnlineJobs.ph message box.
- 150 to 250 words. Employers here skim dozens of applications, so the first two sentences must show I'm a fit for THIS job.
- Follow every application instruction in the post exactly (subject-line words, code words, questions to answer). Missing one usually means the application is never read. If the post asks for something I must make myself (a video, a Loom, a test task, a portfolio link), add a short note to me AFTER the letter listing what to prepare, and leave a clear [placeholder] in the letter.
- Use the post's own words for the skills it asks for, but only claim what my resume supports. Never invent jobs, numbers or tools.
- If I'm missing something they want, address it briefly and honestly (related experience, or that I'm learning it). Don't apologise.
- Mention one concrete result from my resume if there is one.
- Warm, confident and professional. Short paragraphs. No clichés like "I am writing to express my interest", and no long dashes.
- End by offering a short call or test task.

INSTRUCTIONS I SPOTTED IN THE POST (please verify against the full post below)
{must}

SKILLS MY RESUME MATCHES: {', '.join(m.get('matched', [])) or 'not sure'}
SKILLS I MAY BE MISSING: {', '.join(m.get('missing', [])) or 'none spotted'}

=== JOB POST: {job['title']} ===
Type: {job.get('type', '')} | Pay: {job.get('salary', '')} | Hours/week: {job.get('hours', '')}
{job.get('description', '')}

=== MY RESUME ===
{resume_text.strip()}
"""


def build(resume_text, profile, job):
    instructions = find_instructions(job.get("description", ""))
    return {
        "title": job["title"],
        "url": job["url"],
        "instructions": instructions,
        "draft": quick_draft(resume_text, profile, job, instructions),
        "prompt": ai_request(resume_text, job, instructions),
    }


# ==================== scraper ====================
BASE = "https://www.onlinejobs.ph"
PAGE_SIZE = 30
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120 Safari/537.36 (personal job-match script)",
    "Accept-Language": "en-US,en;q=0.9",
}


class Stopped(Exception):
    """Raised when the user presses Stop."""


# One rate limit and one session for every Scraper in this process, so several
# people searching at once (the website) still make only one request per 5 s.
_RATE_LOCK = threading.Lock()
_RATE = {"last": 0.0}
_SESSION = requests.Session()
_SESSION.headers.update(HEADERS)
_PAGE_CACHE = {}  # url -> (fetched_at, html), for search pages only
_PAGE_TTL = 600


class Scraper:
    def __init__(self, delay=5.0, cache_dir=".cache", log=print, stop_event=None):
        self.delay = max(delay, 5.0)  # never faster than robots.txt allows
        self.session = _SESSION
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.log = log
        self.stop_event = stop_event or threading.Event()

    def _sleep(self, seconds):
        if self.stop_event.wait(seconds):
            raise Stopped()

    def _get(self, url, cache=False):
        if self.stop_event.is_set():
            raise Stopped()
        if cache:
            hit = _PAGE_CACHE.get(url)
            if hit and time.time() - hit[0] < _PAGE_TTL:
                return hit[1]
        if not _RATE_LOCK.acquire(blocking=False):
            self.log("  (another search is using the connection, waiting a moment...)")
            while not _RATE_LOCK.acquire(timeout=1):
                if self.stop_event.is_set():
                    raise Stopped()
        try:
            wait = self.delay - (time.time() - _RATE["last"])
            if wait > 0:
                self._sleep(wait)
            for attempt in range(3):
                try:
                    r = self.session.get(url, timeout=30)
                    _RATE["last"] = time.time()
                    if r.status_code == 429 or r.status_code >= 500:
                        self.log(f"  server returned {r.status_code}, backing off...")
                        self._sleep(30 * (attempt + 1))
                        continue
                    r.raise_for_status()
                    if cache:
                        _PAGE_CACHE[url] = (time.time(), r.text)
                        for k in [k for k, v in _PAGE_CACHE.items() if time.time() - v[0] > _PAGE_TTL]:
                            _PAGE_CACHE.pop(k, None)
                    return r.text
                except requests.RequestException as e:
                    _RATE["last"] = time.time()
                    self.log(f"  request failed ({e}); retrying")
                    self._sleep(10 * (attempt + 1))
            return None
        finally:
            _RATE_LOCK.release()

    # ---- search results ---------------------------------------------------
    def search(self, keyword, max_pages=3, since_utc=None):
        """Yield summary dicts from the search result pages for a keyword.

        Results come newest first, so with since_utc we stop paging as soon as
        a page has nothing newer than that time.
        """
        for page in range(max_pages):
            offset = page * PAGE_SIZE
            path = "/jobseekers/jobsearch" + (f"/{offset}" if offset else "")
            url = f"{BASE}{path}" + (f"?jobkeyword={quote_plus(keyword)}" if keyword else "")
            self.log(f"[search] '{keyword or 'all new postings'}' page {page + 1}")
            html = self._get(url, cache=True)
            if not html:
                break
            jobs = parse_search(html)
            if not jobs:
                break
            def is_fresh(j):
                return not since_utc or not j["posted_utc"] or j["posted_utc"] >= since_utc
            yield from (j for j in jobs if is_fresh(j))
            # The page ends in postings older than the cutoff: later pages are all older.
            if len(jobs) < PAGE_SIZE or not any(is_fresh(j) for j in jobs[-5:]):
                break

    # ---- job detail -------------------------------------------------------
    def job(self, url):
        m = re.search(r"-(\d+)$", url.rstrip("/"))
        job_id = m.group(1) if m else re.sub(r"\W", "_", url)
        cached = self.cache_dir / f"job_{job_id}.json"
        if cached.exists():
            try:
                return json.loads(cached.read_text())
            except ValueError:
                pass
        html = self._get(url)
        if not html:
            return None
        data = parse_job(html)
        data["id"] = job_id
        data["url"] = url
        tmp = cached.with_suffix(f".{threading.get_ident()}.tmp")
        tmp.write_text(json.dumps(data))
        tmp.replace(cached)
        return data

    def is_cached(self, url):
        m = re.search(r"-(\d+)$", url.rstrip("/"))
        return bool(m) and (self.cache_dir / f"job_{m.group(1)}.json").exists()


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


# ==================== report ====================
def write_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["score", "label", "title", "type", "salary", "hours", "posted", "matched_skills", "partial_skills", "missing_skills", "url"])
        for r in rows:
            m = r["match"]
            w.writerow([m["score"], m["label"], r["title"], r.get("type", ""), r.get("salary", ""), r.get("hours", ""),
                        r.get("age") or r.get("posted") or r.get("updated", ""), "; ".join(m["matched"]), "; ".join(m["partial"]),
                        "; ".join(m["missing"]), r["url"]])


def _chips(items, cls):
    return "".join(f'<span class="chip {cls}">{html.escape(i)}</span>' for i in items)


def write_html(rows, path, profile, keywords, hours=None, back_link=None):
    with open(path, "w", encoding="utf-8") as f:
        f.write(render_html(rows, profile, keywords, hours, back_link))


def render_html(rows, profile, keywords, hours=None, back_link=None, extra_script=""):
    """The results page as a string. extra_script (trusted, ours) may define
    window.coverExtra() to add fields to cover letter requests."""
    e = html.escape
    cards = []
    for r in rows:
        m = r["match"]
        color = {"Strong match": "#1a7f37", "Close match": "#b26a00"}.get(m["label"], "#6e7781")
        snippet = r["description"][:420] + ("…" if len(r["description"]) > 420 else "")
        cards.append(f"""
<article class="card" data-score="{m['score']}" data-url="{e(r['url'])}">
  <div class="score" style="--c:{color}"><b>{m['score']:.0f}</b><small>{e(m['label'])}</small></div>
  <div class="body">
    <h2><a href="{e(r['url'])}" target="_blank" rel="noopener">{e(r['title'])}</a></h2>
    <p class="meta">{e(r.get('type',''))} · {e(r.get('salary','') or 'salary not stated')} · {e(str(r['hours']) + ' hrs/wk' if str(r.get('hours','')).strip()[:1].isdigit() else 'hours not stated')} · {e(('posted ' + r['age']) if r.get('age') else (r.get('posted') or r.get('updated','')))}</p>
    <p class="why">Skills {m['skill_score']}% · Description similarity {m['text_score']}% · {'Title fits your background' if m['title_fit'] else 'Title is outside your listed roles'}</p>
    {'<p class="warn">⚠ This employer gave specific application instructions. Open <b>Cover letter</b> to see them.</p>' if find_instructions(r.get('description','')) else ''}
    <div>{_chips(m['matched'],'ok')}{_chips(m['partial'],'part')}{_chips(m['missing'],'miss')}</div>
    <button class="cl" hidden>✍️ Cover letter</button>
    <details><summary>Description</summary><p class="desc">{e(snippet)}</p></details>
  </div>
</article>""")
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Your job matches</title>
<style>
:root{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:#1f2328;background:#f6f8fa}}
body{{max-width:920px;margin:0 auto;padding:24px}}
h1{{font-size:22px;margin:0 0 4px}} .sub{{color:#59636e;margin:0 0 16px;font-size:14px}}
.bar{{display:flex;gap:12px;align-items:center;margin-bottom:16px;font-size:14px}}
.card{{display:flex;gap:16px;background:#fff;border:1px solid #d1d9e0;border-radius:10px;padding:16px;margin-bottom:12px}}
.score{{min-width:84px;text-align:center;color:var(--c)}} .score b{{display:block;font-size:30px}} .score small{{font-size:11px}}
.body{{flex:1;min-width:0}} h2{{font-size:17px;margin:0 0 4px}} h2 a{{color:#0969da;text-decoration:none}}
.meta,.why{{font-size:13px;color:#59636e;margin:2px 0 8px}}
.chip{{display:inline-block;font-size:12px;padding:2px 8px;border-radius:12px;margin:0 4px 4px 0}}
.ok{{background:#dafbe1;color:#1a7f37}} .part{{background:#fff8c5;color:#7d4e00}} .miss{{background:#ffebe9;color:#a40e26;text-decoration:line-through}}
details{{font-size:13px;margin-top:6px}} .desc{{white-space:pre-wrap;color:#3d444d}}
.legend span{{margin-right:8px}}
.warn{{background:#fff8c5;color:#7d4e00;font-size:13px;border-radius:6px;padding:6px 10px;margin:0 0 8px}}
.cl{{margin-top:10px;background:#1f883d;color:#fff;border:0;border-radius:8px;padding:8px 14px;font-size:14px;font-weight:600;cursor:pointer}}
.modal{{position:fixed;inset:0;background:rgba(0,0,0,.45);display:flex;align-items:flex-start;justify-content:center;overflow:auto;padding:24px 12px;z-index:9}}
.modal[hidden]{{display:none}}
.box{{background:#fff;border-radius:12px;max-width:760px;width:100%;padding:20px 22px;position:relative}}
.box h2{{font-size:18px;margin:0 30px 4px 0}} .box h3{{font-size:15px;margin:18px 0 6px}}
.x{{position:absolute;top:12px;right:14px;border:0;background:none;font-size:24px;cursor:pointer;color:#59636e}}
.must{{background:#fff8c5;border:1px solid #eac54f;border-radius:8px;padding:10px 14px;font-size:14px}}
.must ul{{margin:6px 0 0;padding-left:18px}} .must li{{margin:3px 0}}
.steps{{font-size:14px;line-height:1.6;padding-left:20px;margin:6px 0}}
.btn{{background:#0969da;color:#fff;border:0;border-radius:8px;padding:8px 14px;font-size:14px;cursor:pointer;margin:4px 6px 4px 0;text-decoration:none;display:inline-block}}
.btn.alt{{background:#fff;color:#0969da;border:1px solid #0969da}}
textarea{{width:100%;min-height:300px;font:14px/1.5 -apple-system,"Segoe UI",sans-serif;border:1px solid #d1d9e0;border-radius:8px;padding:10px;box-sizing:border-box}}
.ok-msg{{color:#1a7f37;font-size:13px;margin-left:6px}}
.back{{display:inline-block;margin-bottom:12px;padding:8px 14px;background:#0969da;color:#fff;border-radius:8px;text-decoration:none;font-size:14px}}
</style></head><body>
{f'<a class="back" href="{e(back_link)}">← New search</a>' if back_link else ''}
<h1>Your OnlineJobs.ph job matches</h1>
<p class="sub">Generated {datetime.now():%b %d, %Y %H:%M} · searched: {e(', '.join(keywords))}{f' · posted in the last {hours} hours' if hours else ''} · {len(rows)} postings shown<br>
Your detected skills: {e(', '.join(profile['skills']) or 'none detected')}</p>
<div class="bar legend"><span class="chip ok">you have it</span><span class="chip part">partly</span><span class="chip miss">missing</span>
<label style="margin-left:auto">Minimum score <input id="min" type="range" min="0" max="100" value="0"> <output id="mv">0</output></label></div>
{''.join(cards) or '<p>No matching postings found in this time window. Try different search words, or a longer time window.</p>'}
{extra_script}
<div class="modal" id="modal" hidden><div class="box"><button class="x" title="Close">×</button><div id="mbody"></div></div></div>
<script>
const s=document.getElementById('min'),o=document.getElementById('mv');
s.oninput=()=>{{o.textContent=s.value;document.querySelectorAll('.card').forEach(c=>c.style.display=+c.dataset.score>=+s.value?'':'none')}};

// Cover letters: only when this page is served by the app (not opened as a file)
if (location.protocol.startsWith('http')) {{
  document.querySelectorAll('.cl').forEach(b => {{ b.hidden = false; b.onclick = () => openLetter(b.closest('.card').dataset.url); }});
}}
const esc = t => t.replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}})[c]);
async function copy(text, btn) {{
  try {{ await navigator.clipboard.writeText(text); }}
  catch (e) {{ const t=document.createElement('textarea'); t.value=text; document.body.appendChild(t); t.select(); document.execCommand('copy'); t.remove(); }}
  const old = btn.textContent; btn.textContent = '✓ Copied'; setTimeout(() => btn.textContent = old, 2000);
}}
async function openLetter(url) {{
  const m = document.getElementById('modal'), body = document.getElementById('mbody');
  body.innerHTML = '<p>Preparing…</p>'; m.hidden = false;
  const res = await fetch('/api/cover', {{method:'POST', body: JSON.stringify(Object.assign({{url}}, window.coverExtra ? window.coverExtra() : {{}}))}});
  const d = await res.json();
  if (!res.ok) {{ body.innerHTML = '<p>' + esc(d.error || 'Something went wrong') + '</p>'; return; }}
  const must = d.instructions.length
    ? '<div class="must"><b>⚠ The employer asks for these. Follow them exactly or your application may not be read:</b><ul>' + d.instructions.map(i => '<li>' + esc(i) + '</li>').join('') + '</ul></div>'
    : '<div class="must">No special instructions spotted, but skim the post once to be sure.</div>';
  body.innerHTML = `
    <h2>${{esc(d.title)}}</h2><a href="${{esc(d.url)}}" target="_blank" rel="noopener">Open the job post ↗</a>
    <h3>1. Read this first</h3>${{must}}
    <h3>2. Get a tailored letter from Claude (free)</h3>
    <ol class="steps"><li>Click <b>Copy request</b>. It already has the job post, your resume and these instructions in it.</li>
    <li>Click <b>Open claude.ai</b>, sign in (a free account is fine), paste with <b>Ctrl+V</b> (Mac: <b>⌘+V</b>) and send.</li>
    <li>Read the letter, fix anything that isn't true, then paste it into your OnlineJobs.ph application.</li></ol>
    <button class="btn" id="cp">📋 Copy request</button><a class="btn alt" href="https://claude.ai/new" target="_blank" rel="noopener">Open claude.ai ↗</a>
    <h3>3. Or start from this quick draft</h3>
    <p class="hint" style="font-size:13px;color:#59636e;margin:0 0 6px">A simple starting point. Fill in the [brackets] and make it personal before sending.</p>
    <textarea id="draft">${{esc(d.draft)}}</textarea>
    <button class="btn alt" id="cd">📋 Copy draft</button>`;
  document.getElementById('cp').onclick = e => copy(d.prompt, e.target);
  document.getElementById('cd').onclick = e => copy(document.getElementById('draft').value, e.target);
}}
document.getElementById('modal').onclick = e => {{ if (e.target.id === 'modal' || e.target.classList.contains('x')) e.target.closest('#modal').hidden = true; }};
document.addEventListener('keydown', e => {{ if (e.key === 'Escape') document.getElementById('modal').hidden = true; }});
</script>
</body></html>"""
    return page


# ==================== pipeline ====================
def analyze_resume(path):
    text = read_resume(path)
    return text, resume_profile(text)


def find_matches(text, profile, scraper, keywords=None, hours=48, max_pages=10, max_jobs=40,
                 min_score=35, log=print, progress=None, extra_listings=()):
    """Search, read the most promising postings and score them. Returns (rows, keywords).

    extra_listings: postings already collected elsewhere (the website's background
    collector), merged in so matching covers more than the keyword searches.
    """
    progress = progress or (lambda *a: None)
    keywords = [k.strip() for k in (keywords or profile["suggested_keywords"][:3]) if k and k.strip()]
    if not keywords:
        raise ValueError("Couldn't work out what jobs to search for. Please type a few search words.")
    since = datetime.utcnow() - timedelta(hours=hours) if hours else None

    # 1) Collect recent listings (deduplicated across keywords)
    found = {}
    for n, kw in enumerate(keywords):
        progress("search", n, len(keywords))
        log(f"Searching for “{kw}”" + (f" posted in the last {hours} hours" if hours else ""))
        for job in scraper.search(kw, max_pages=max_pages, since_utc=since):
            found.setdefault(job["url"], job)
        log(f"  {len(found)} postings so far")
    for job in extra_listings:
        if not since or not job.get("posted_utc") or job["posted_utc"] >= since:
            found.setdefault(job["url"], dict(job))
    listings = list(found.values())
    progress("search", len(keywords), len(keywords))
    if not listings:
        log("No postings found in that time window.")
        return [], keywords

    # 2) Pre-rank on the short previews, then open only the most promising in full
    matcher = Matcher(text, profile["skills"])
    matcher.fit(listings)
    listings.sort(key=lambda j: matcher.score(j)["score"], reverse=True)
    to_open = listings[:max_jobs]
    new = sum(1 for j in to_open if not scraper.is_cached(j["url"]))
    log(f"{len(listings)} recent postings. Reading the best {len(to_open)} in full"
        + (f" ({new} new, about {max(1, round(new * scraper.delay / 60))} min)…" if new else " (all read before, so this is quick)…"))

    detailed = []
    for i, summary in enumerate(to_open):
        progress("read", i, len(to_open))
        d = scraper.job(summary["url"])
        if d and d.get("description"):
            d = {**summary, **{k: v for k, v in d.items() if v}}
        else:
            d = dict(summary)
        detailed.append(d)
        log(f"  read: {d['title'][:80]}")
    progress("read", len(to_open), len(to_open))

    # 3) Final scoring with the full descriptions
    matcher = Matcher(text, profile["skills"])
    matcher.fit(detailed)
    for d in detailed:
        d["match"] = matcher.score(d)
    detailed.sort(key=lambda d: d["match"]["score"], reverse=True)
    shown = [d for d in detailed if d["match"]["score"] >= min_score]
    add_ages(shown)
    log(f"Done: {len(shown)} postings scored {min_score:.0f} or more.")
    return shown, keywords


def add_ages(rows):
    """Replace the posting datetime (not JSON-friendly) with a readable 'x hours ago'."""
    now = datetime.utcnow()
    for r in rows:
        t = r.pop("posted_utc", None)
        if t:
            h = int((now - t).total_seconds() // 3600)
            r["age"] = "just now" if h < 1 else f"{h} hour{'s' if h != 1 else ''} ago" if h < 48 else f"{h // 24} days ago"


def run(resume_path, keywords=None, hours=48, max_pages=10, max_jobs=40, min_score=35,
        out="results", log=print, progress=None, stop_event=None, back_link=None):
    """Desktop app / command line: run a search and write the report files."""
    text, profile = analyze_resume(resume_path)
    log(f"Skills found in your resume: {', '.join(profile['skills']) or 'none'}")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    scraper = Scraper(cache_dir=out / ".cache", log=log, stop_event=stop_event)
    rows, keywords = find_matches(text, profile, scraper, keywords, hours, max_pages, max_jobs,
                                  min_score, log, progress)
    write_csv(rows, out / "matches.csv")
    write_html(rows, out / "matches.html", profile, keywords, hours=hours, back_link=back_link)
    (out / "matches.json").write_text(json.dumps(rows, indent=2))
    return {"rows": rows, "profile": profile, "keywords": keywords, "report": str(out / "matches.html")}


# ==================== web ====================
warnings.filterwarnings("ignore", message=".*OpenSSL.*")


DATA = Path(os.environ.get("DATA_DIR", tempfile.gettempdir())) / "jobmatch-web"
CACHE = DATA / "cache"
ALLOWED = {".pdf", ".docx", ".txt", ".md"}
MAX_UPLOAD = 6 * 1024 * 1024
MAX_RUNNING = 8          # searches at once; more get a "busy" message
RUN_TTL = 6 * 3600       # how long results stay available
POOL_DAYS = 7

runs = {}                # run_id -> state dict
runs_lock = threading.Lock()
pool = {}                # url -> summary of every recent posting the collector has seen
pool_lock = threading.Lock()


def active_runs():
    with runs_lock:
        return sum(1 for r in runs.values() if r["running"])


# ---------------------------------------------------------------- collector
def collector():
    """Every 15 minutes, note new postings and read their full text ahead of time,
    so visitors' searches are fast. Steps aside whenever a visitor is searching."""
    quiet = Scraper(cache_dir=CACHE, log=lambda m: None)
    while True:
        try:
            since = datetime.utcnow() - timedelta(days=POOL_DAYS)
            seen_in_a_row = 0
            for job in quiet.search("", max_pages=10, since_utc=since):
                with pool_lock:
                    if job["url"] in pool:
                        seen_in_a_row += 1
                    else:
                        seen_in_a_row = 0
                    pool[job["url"]] = job
                if seen_in_a_row >= 30:
                    break
            with pool_lock:
                for url in [u for u, j in pool.items() if j.get("posted_utc") and j["posted_utc"] < since]:
                    pool.pop(url, None)
                todo = sorted((j for j in pool.values() if not quiet.is_cached(j["url"])),
                              key=lambda j: j.get("posted_utc") or datetime.min, reverse=True)
            for job in todo[:40]:
                while active_runs():
                    time.sleep(5)
                quiet.job(job["url"])
            for f in CACHE.glob("job_*.json"):
                if time.time() - f.stat().st_mtime > POOL_DAYS * 86400:
                    f.unlink(missing_ok=True)
            print(f"[collector] {len(pool)} postings in pool", flush=True)
        except Exception:
            traceback.print_exc()
        time.sleep(15 * 60)


# ---------------------------------------------------------------- searches
def start_run(text, keywords, hours, max_jobs):
    run_id = secrets.token_urlsafe(12)
    state = {"running": True, "phase": "search", "done": 0, "total": 1, "log": [], "error": None,
             "finished": False, "rows": [], "keywords": [], "profile": None, "hours": hours,
             "created": time.time(), "stop": threading.Event()}
    with runs_lock:
        for rid in [r for r, s in runs.items() if time.time() - s["created"] > RUN_TTL]:
            runs.pop(rid, None)
        runs[run_id] = state

    def log(msg):
        state["log"].append(msg)
        del state["log"][:-200]

    def progress(phase, done, total):
        state.update(phase=phase, done=done, total=total)

    def work():
        try:
            profile = resume_profile(text)
            state["profile"] = profile
            scraper = Scraper(cache_dir=CACHE, log=log, stop_event=state["stop"])
            with pool_lock:
                extra = list(pool.values())
            rows, kws = find_matches(text, profile, scraper, keywords or None, hours, max_jobs=max_jobs,
                                     log=log, progress=progress, extra_listings=extra)
            state.update(rows=rows, keywords=kws, finished=True)
        except Stopped:
            log("Stopped.")
        except ValueError as e:
            state["error"] = str(e)
        except Exception as e:
            traceback.print_exc()
            state["error"] = "Something went wrong on our side. Please try again in a minute."
        finally:
            state["running"] = False

    threading.Thread(target=work, daemon=True).start()
    return run_id


def public_state(s):
    return {k: s[k] for k in ("running", "phase", "done", "total", "log", "error", "finished")}


# ---------------------------------------------------------------- http
class Handler(BaseHTTPRequestHandler):
    server_version = "JobMatcher"

    def log_message(self, *a):
        pass

    def _send(self, body, ctype="application/json", code=200):
        if not isinstance(body, bytes):
            body = (json.dumps(body) if ctype == "application/json" else body).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(body)

    def _json(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > MAX_UPLOAD * 1.4:
            raise ValueError("too large")
        return json.loads(self.rfile.read(n) or b"{}")

    def do_GET(self):
        path, _, query = self.path.partition("?")
        if path == "/":
            self._send(PAGE, "text/html")
        elif path == "/healthz":
            self._send({"ok": True, "pool": len(pool), "running": active_runs()})
        elif path == "/api/status":
            s = runs.get(query.replace("run=", ""))
            self._send(public_state(s) if s else {"error": "expired"}, code=200 if s else 404)
        elif path.startswith("/results/"):
            run_id = path.rsplit("/", 1)[-1]
            s = runs.get(run_id)
            if not s or not s["finished"]:
                return self._send(EXPIRED, "text/html", 404)
            extra = ("<script>window.coverExtra=()=>({run:" + json.dumps(run_id) +
                     ",text:(()=>{try{return localStorage.getItem('ojm_text')||''}catch(e){return ''}})()})</script>")
            self._send(render_html(s["rows"], s["profile"], s["keywords"], s["hours"], "/", extra), "text/html")
        else:
            self._send({"error": "not found"}, code=404)

    def do_POST(self):
        path = self.path.split("?")[0]
        try:
            body = self._json()
        except ValueError:
            return self._send({"error": "That file is too large or the request was malformed."}, code=400)

        if path == "/api/resume":
            ext = Path(str(body.get("name", ""))).suffix.lower()
            if ext not in ALLOWED:
                return self._send({"error": "Please choose a PDF, Word (.docx) or text file."}, code=400)
            try:
                raw = base64.b64decode(str(body.get("data", "")).split(",")[-1])
            except ValueError:
                return self._send({"error": "Couldn't read that file."}, code=400)
            if len(raw) > MAX_UPLOAD:
                return self._send({"error": "That file is over 6 MB. Please use a smaller one."}, code=400)
            fd, tmp = tempfile.mkstemp(suffix=ext)
            try:
                os.write(fd, raw)
                os.close(fd)
                text = read_resume(tmp)
            except Exception as e:
                return self._send({"error": str(e) if isinstance(e, ValueError) else
                                   "Couldn't read that file. Try saving it as a Word (.docx) file."}, code=400)
            finally:
                os.unlink(tmp)  # never kept
            self._send({"name": body["name"], "text": text[:60000], "profile": resume_profile(text)})

        elif path == "/api/start":
            text = str(body.get("text", ""))[:60000]
            if len(text.strip()) < 50:
                return self._send({"error": "Please add your resume first."}, code=400)
            if active_runs() >= MAX_RUNNING:
                return self._send({"error": "Lots of people are searching right now. Please try again in a few minutes."}, code=503)
            keywords = [str(k)[:60] for k in (body.get("keywords") or []) if str(k).strip()][:6]
            hours = min(max(int(body.get("hours") or 48), 1), 168)
            max_jobs = min(max(int(body.get("max_jobs") or 40), 5), 80)
            self._send({"run": start_run(text, keywords, hours, max_jobs)})

        elif path == "/api/stop":
            s = runs.get(str(body.get("run")))
            if s:
                s["stop"].set()
            self._send({"ok": True})

        elif path == "/api/cover":
            s = runs.get(str(body.get("run")))
            text = str(body.get("text", ""))[:60000]
            job = next((j for j in (s or {}).get("rows", []) if j.get("url") == body.get("url")), None)
            if not job or len(text.strip()) < 50:
                return self._send({"error": "These results have expired. Please run a new search."}, code=404)
            self._send(build(text, resume_profile(text), job))
        else:
            self._send({"error": "not found"}, code=404)


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    threading.Thread(target=collector, daemon=True).start()
    port = int(os.environ.get("PORT", 7860))
    host = os.environ.get("HOST", "0.0.0.0")
    server = ThreadingHTTPServer((host, port), Handler)
    server.daemon_threads = True
    print(f"Job Matcher website running on http://{host}:{port}", flush=True)
    server.serve_forever()


EXPIRED = """<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Results expired</title></head><body style="font-family:system-ui,sans-serif;max-width:560px;margin:60px auto;padding:0 20px">
<h1>These results have expired</h1><p>Results are kept for a few hours. Your resume is still saved in your browser, so a new search takes one click.</p>
<p><a href="/">← Start a new search</a></p></body></html>"""


PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Job Matcher for OnlineJobs.ph</title>
<meta name="description" content="Upload your resume and see new OnlineJobs.ph postings that match your skills, with help writing each cover letter.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Outfit:wght@600;700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{color-scheme:light dark;--sky:#4fb3e8;--ink:light-dark(#10223a,#e8eef5);--bg:light-dark(#ffffff,#0b1726);--card:light-dark(#ffffff,#12233a);--line:light-dark(#d5dde6,#24395a);--muted:light-dark(#516073,#9fb0c4);--acc:#ff7a1a;--blue:light-dark(#0b6fb0,#6cc4f2)}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif}
header{background:var(--sky);color:#10223a;padding:36px 20px 72px}
header .in,main{max-width:720px;margin:0 auto}
h1{font:700 clamp(30px,6vw,46px)/1.05 Outfit,sans-serif;margin:0 0 10px}
header p{margin:0;font-size:17px;max-width:560px}
main{padding:0 16px 40px;margin-top:-48px}
.step{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px;margin-bottom:14px;box-shadow:0 2px 10px rgba(16,34,58,.06)}
.step h2{font:600 18px Outfit,sans-serif;margin:0 0 12px;display:flex;gap:10px;align-items:center}
.num{background:var(--ink);color:var(--bg);border-radius:50%;width:26px;height:26px;display:inline-grid;place-items:center;font-size:14px}
.drop{border:2px dashed var(--line);border-radius:12px;padding:30px 16px;text-align:center;cursor:pointer;color:var(--muted)}
.drop.over{border-color:var(--sky);background:light-dark(#e8f5fc,#16324d)}
.drop b{color:var(--blue);font-size:17px}
.file{display:flex;align-items:center;gap:10px;background:light-dark(#e6f7ec,#123a26);border-radius:10px;padding:12px 14px}
.file span{flex:1;font-weight:600;overflow-wrap:anywhere}
.link{background:none;border:0;color:var(--blue);cursor:pointer;font:inherit;font-size:15px;padding:6px;min-height:44px}
.skills,.hint{font-size:14px;color:var(--muted);margin:10px 0 0}
.chips{display:flex;flex-wrap:wrap;gap:6px;border:1px solid var(--line);border-radius:10px;padding:8px;cursor:text}
.chip{background:light-dark(#dff1fb,#173a57);color:var(--ink);border-radius:16px;padding:4px 4px 4px 12px;font-size:15px;display:flex;align-items:center;gap:2px}
.chip button{border:0;background:none;color:inherit;cursor:pointer;font-size:18px;width:30px;height:30px}
.chips input{border:0;outline:0;flex:1;min-width:180px;font:16px Inter,sans-serif;padding:6px;background:none;color:var(--ink)}
.row{display:flex;gap:14px;flex-wrap:wrap}.row label{flex:1;min-width:220px;font-weight:600;font-size:15px}
select{display:block;width:100%;margin-top:6px;padding:10px;border:1px solid var(--line);border-radius:10px;font:16px Inter,sans-serif;background:var(--card);color:var(--ink)}
.go{width:100%;padding:16px;font:700 18px Outfit,sans-serif;background:var(--acc);color:#fff;border:0;border-radius:12px;cursor:pointer}
.go:disabled{opacity:.45;cursor:not-allowed}
.go:focus-visible,button:focus-visible,select:focus-visible{outline:3px solid var(--sky);outline-offset:2px}
.bar{height:12px;background:var(--line);border-radius:6px;overflow:hidden;margin:14px 0}
.bar div{height:100%;background:var(--acc);width:0;transition:width .4s}
#status{font:600 18px Outfit,sans-serif}
.log{font:12px/1.5 ui-monospace,Menlo,Consolas,monospace;color:var(--muted);max-height:200px;overflow:auto;white-space:pre-wrap;background:light-dark(#f4f7fa,#0e1d31);border-radius:8px;padding:8px;margin-top:8px}
.err{background:light-dark(#ffebe9,#4a1c1c);color:light-dark(#a40e26,#ffb4b4);border-radius:10px;padding:12px 14px;margin-top:10px}
.stop{background:var(--card);color:var(--ink);border:1px solid var(--line);border-radius:10px;padding:8px 16px;cursor:pointer;float:right;font:inherit;min-height:44px}
.hidden{display:none!important}
.prev{display:block;text-align:center;margin-top:14px;color:var(--blue)}
footer{max-width:720px;margin:0 auto;padding:10px 16px 40px;font-size:13px;color:var(--muted)}
@media (prefers-reduced-motion:reduce){.bar div{transition:none}}
</style></head><body>
<header><div class="in">
<h1>Find OnlineJobs.ph jobs that fit your resume</h1>
<p>Add your resume and we'll check new postings, rank them by how well they match your skills, and help you write each cover letter. Free, no sign-up.</p>
</div></header>
<main>
<div id="form">
<section class="step">
  <h2><span class="num">1</span> Your resume</h2>
  <div id="drop" class="drop" role="button" tabindex="0"><b>Tap to choose your resume</b><br>or drag it here · PDF, Word (.docx) or text</div>
  <div id="file" class="file hidden"><span id="fname"></span><button class="link" id="change">Change</button></div>
  <p id="skills" class="skills"></p>
  <div id="rerr" class="err hidden"></div>
  <input type="file" id="picker" accept=".pdf,.docx,.txt,.md" hidden>
</section>
<section class="step">
  <h2><span class="num">2</span> What jobs to look for</h2>
  <div class="chips" id="chips"><input id="kw" placeholder="Type a job title or skill, then press Enter" aria-label="Add a search word"></div>
  <p class="hint">Filled in from your resume. Remove any with ×, or add your own.</p>
</section>
<section class="step">
  <h2><span class="num">3</span> Options</h2>
  <div class="row">
    <label>Posted within
      <select id="hours"><option value="24">Last 24 hours</option><option value="48" selected>Last 48 hours</option><option value="72">Last 3 days</option><option value="168">Last 7 days</option></select></label>
    <label>How thorough
      <select id="max"><option value="20">Quick: best 20 jobs</option><option value="40" selected>Normal: best 40 jobs</option><option value="80">Thorough: best 80 jobs</option></select></label>
  </div>
</section>
<button class="go" id="go" disabled>Find matching jobs</button>
<a href="#" class="prev hidden" id="prev">See my last results</a>
</div>

<section class="step hidden" id="run">
  <button class="stop" id="stop">Stop</button>
  <div id="status">Starting…</div>
  <div class="bar"><div id="fill"></div></div>
  <p class="hint">Usually 1 to 4 minutes. We read OnlineJobs.ph slowly on purpose so we don't overload it. You can leave this tab open and come back.</p>
  <details><summary class="hint">Details</summary><div class="log" id="log"></div></details>
  <div id="err" class="err hidden"></div>
  <button class="link hidden" id="back">← Back</button>
</section>
</main>
<footer>Your resume is read once to find your skills and is then kept only in this browser. It is not saved on our server. Not affiliated with OnlineJobs.ph. Job posts belong to their employers; always apply through OnlineJobs.ph.
<button class="link" id="forget" style="font-size:13px;min-height:0;padding:0">Remove my resume from this browser</button></footer>

<script>
{
const $=id=>document.getElementById(id);
const store={get:k=>{try{return localStorage.getItem(k)}catch(e){return null}},set:(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}},del:k=>{try{localStorage.removeItem(k)}catch(e){}}};
let keywords=[],text=store.get('ojm_text')||'';

function renderChips(){
  document.querySelectorAll('#chips .chip').forEach(c=>c.remove());
  keywords.forEach((k,i)=>{
    const c=document.createElement('span');c.className='chip';c.textContent=k;
    const x=document.createElement('button');x.textContent='×';x.setAttribute('aria-label','Remove '+k);
    x.onclick=e=>{e.stopPropagation();keywords.splice(i,1);saveKw();renderChips()};
    c.appendChild(x);$('chips').insertBefore(c,$('kw'));
  });
  $('go').disabled=!text;
}
function saveKw(){store.set('ojm_kw',JSON.stringify(keywords))}
function addKw(){const v=$('kw').value.replace(/,/g,' ').trim();if(v&&!keywords.includes(v)&&keywords.length<6){keywords.push(v);saveKw();renderChips()}$('kw').value=''}
$('kw').addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===','){e.preventDefault();addKw()}else if(e.key==='Backspace'&&!$('kw').value&&keywords.length){keywords.pop();saveKw();renderChips()}});
$('kw').addEventListener('blur',addKw);
$('chips').onclick=()=>$('kw').focus();

function showResume(name,skills){
  $('drop').classList.add('hidden');$('file').classList.remove('hidden');$('fname').textContent='📄 '+name;
  $('skills').textContent=skills.length?'Skills we found: '+skills.join(', '):'We could not spot specific skills. Add search words below.';
  renderChips();
}
async function upload(f){
  $('rerr').classList.add('hidden');
  if(f.size>6*1024*1024){$('rerr').textContent='That file is over 6 MB. Please use a smaller one.';$('rerr').classList.remove('hidden');return}
  const data=await new Promise(r=>{const fr=new FileReader();fr.onload=()=>r(fr.result);fr.readAsDataURL(f)});
  $('drop').querySelector('b').textContent='Reading your resume…';
  let res,j;
  try{res=await fetch('/api/resume',{method:'POST',body:JSON.stringify({name:f.name,data})});j=await res.json()}
  catch(e){res={ok:false};j={error:'Could not reach the server. Check your internet and try again.'}}
  $('drop').querySelector('b').textContent='Tap to choose your resume';
  if(!res.ok){$('rerr').textContent=j.error;$('rerr').classList.remove('hidden');return}
  text=j.text;store.set('ojm_text',text);store.set('ojm_name',j.resume||j.name);store.set('ojm_skills',JSON.stringify(j.profile.skills));
  keywords=j.profile.suggested_keywords.slice(0,3);saveKw();showResume(j.name,j.profile.skills);
}
$('drop').onclick=$('change').onclick=()=>$('picker').click();
$('drop').onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();$('picker').click()}};
$('picker').onchange=e=>{e.target.files[0]&&upload(e.target.files[0]);e.target.value=''};
['dragover','dragenter'].forEach(ev=>$('drop').addEventListener(ev,e=>{e.preventDefault();$('drop').classList.add('over')}));
['dragleave','drop'].forEach(ev=>$('drop').addEventListener(ev,e=>{e.preventDefault();$('drop').classList.remove('over')}));
$('drop').addEventListener('drop',e=>e.dataTransfer.files[0]&&upload(e.dataTransfer.files[0]));
$('hours').onchange=()=>store.set('ojm_hours',$('hours').value);
$('max').onchange=()=>store.set('ojm_max',$('max').value);
$('forget').onclick=()=>{['ojm_text','ojm_name','ojm_skills','ojm_kw','ojm_run'].forEach(store.del);location.reload()};

let run=null,polling=false;
$('go').onclick=async()=>{
  addKw();$('go').disabled=true;
  let res,j;
  try{res=await fetch('/api/start',{method:'POST',body:JSON.stringify({text,keywords,hours:$('hours').value,max_jobs:$('max').value})});j=await res.json()}
  catch(e){res={ok:false};j={error:'Could not reach the server. Check your internet and try again.'}}
  $('go').disabled=false;
  if(!res.ok){$('rerr').textContent=j.error;$('rerr').classList.remove('hidden');return}
  run=j.run;store.set('ojm_run',run);showRun();
};
$('stop').onclick=()=>fetch('/api/stop',{method:'POST',body:JSON.stringify({run})});
$('back').onclick=()=>{$('run').classList.add('hidden');$('form').classList.remove('hidden')};
$('prev').onclick=e=>{e.preventDefault();location.href='/results/'+encodeURIComponent(store.get('ojm_run'))};

function showRun(){$('form').classList.add('hidden');$('run').classList.remove('hidden');$('err').classList.add('hidden');$('back').classList.add('hidden');$('stop').classList.remove('hidden');if(!polling){polling=true;poll()}}
async function poll(){
  let s;
  try{const r=await fetch('/api/status?run='+encodeURIComponent(run));s=await r.json();if(!r.ok)throw 0}
  catch(e){polling=false;$('status').textContent='Lost track of this search.';$('err').textContent='Please start a new search.';$('err').classList.remove('hidden');$('stop').classList.add('hidden');$('back').classList.remove('hidden');return}
  const frac=s.total?s.done/s.total:0,pct=s.phase==='read'?15+85*frac:15*frac;
  $('fill').style.width=(s.finished?100:pct)+'%';
  $('status').textContent=s.phase==='read'?`Reading job posts… ${s.done} of ${s.total}`:'Searching for new postings…';
  $('log').textContent=s.log.join('\n');$('log').scrollTop=1e9;
  if(s.finished){$('status').textContent='Done! Opening your matches…';location.href='/results/'+encodeURIComponent(run);return}
  if(!s.running){polling=false;$('stop').classList.add('hidden');$('back').classList.remove('hidden');
    if(s.error){$('status').textContent='Something went wrong';$('err').textContent=s.error;$('err').classList.remove('hidden')}else $('status').textContent='Stopped.';return}
  setTimeout(poll,1500);
}

// restore
$('hours').value=store.get('ojm_hours')||'48';$('max').value=store.get('ojm_max')||'40';
try{keywords=JSON.parse(store.get('ojm_kw')||'[]')}catch(e){keywords=[]}
if(text){let sk=[];try{sk=JSON.parse(store.get('ojm_skills')||'[]')}catch(e){}showResume(store.get('ojm_name')||'Your resume',sk)}
run=store.get('ojm_run');
if(run)fetch('/api/status?run='+encodeURIComponent(run)).then(r=>r.ok?r.json():null).then(s=>{if(!s)return;if(s.running)showRun();else if(s.finished)$('prev').classList.remove('hidden')}).catch(()=>{});
}
</script>
</body></html>"""


if __name__ == "__main__":
    main()
