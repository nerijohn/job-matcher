# Job Matcher for OnlineJobs.ph

**Website: https://nerijohn.github.io/job-matcher/**

Upload a resume and see recent OnlineJobs.ph postings ranked by how well they match, with help writing each cover letter (including the employer's hidden application instructions).

- Free, no sign-up. The resume is read inside the visitor's browser and never uploaded.
- `collect.py` runs every hour on GitHub Actions (`.github/workflows/collect.yml`). It reads new public postings at most once every 5 seconds (the site's robots.txt crawl delay) and saves the last 3 days to `docs/jobs.json`.
- `docs/index.html` is the whole website, served by GitHub Pages.

Not affiliated with OnlineJobs.ph. Always apply through OnlineJobs.ph.
