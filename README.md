# Job Matcher for OnlineJobs.ph

A small website: upload a resume and see new OnlineJobs.ph postings ranked by how well they match, with help writing each cover letter (including the employer's hidden application instructions).

- Resumes are read once to find skills, then kept only in the visitor's browser. They are never saved on the server.
- Reads OnlineJobs.ph at most once every 5 seconds (its robots.txt crawl delay), shared across all visitors.
- Not affiliated with OnlineJobs.ph. Always apply through OnlineJobs.ph.

## Run it
- **Render / any Docker host:** deploy this repo with the included `Dockerfile`. The app listens on `$PORT`.
- **Locally:** `pip install -r requirements.txt` then `python app.py`, and open http://127.0.0.1:7860
