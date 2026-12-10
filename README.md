# AI-Based Technical SEO Audit System

Intermediate-level portfolio project built with **Python Flask, MySQL, HTML, CSS, JavaScript, Bootstrap, Requests and BeautifulSoup**.

> This version uses a transparent rule-based audit engine with recommendation generation. It is an AI-assisted foundation, not a trained machine-learning model. An LLM integration can later rewrite findings into prioritized plain-language action plans. Never present heuristic checks as verified Google ranking or indexing data.

## Features
- Crawl a user-submitted website with a configurable 1–30 page limit.
- Same-host crawling, robots.txt checks, request timeout, response-size cap and polite delay.
- Checks HTTP errors, missing/long title, meta description, H1 structure, canonical tag, noindex meta, HTTPS, viewport, image alt attributes, visible text volume and basic response time.
- Stores audits, pages and findings in MySQL through SQLAlchemy.
- Dashboard, audit score, issue chart, page inventory and CSV export.
- SQLite fallback for a quick local demonstration.

## Project structure
```text
ai_technical_seo_audit/
├── app.py
├── crawler.py
├── models.py
├── seed_demo.py
├── requirements.txt
├── .env.example
├── schema.sql
├── README.md
├── templates/
│   ├── base.html
│   ├── index.html
│   └── report.html
└── static/css/style.css
```

## 1. Requirements
- Python 3.10+
- MySQL 8+ (optional for quick SQLite demo)
- Internet access to crawl a publicly reachable website
- VS Code or another Python IDE

## 2. Create and activate virtual environment
Windows PowerShell:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
Windows CMD:
```bat
python -m venv venv
venv\Scripts\activate
```
macOS/Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

## 3. Install dependencies
```bash
pip install -r requirements.txt
```

## 4. Configure MySQL
Start MySQL, then run the SQL in `schema.sql` using MySQL Workbench or the MySQL CLI. Update `.env.example` values and save the file as `.env`:
```env
SECRET_KEY=your-long-random-secret
DATABASE_URL=mysql+pymysql://seo_user:strong_password@localhost:3306/seo_audit_db?charset=utf8mb4
FLASK_DEBUG=1
```
If you want to test without MySQL, set:
```env
DATABASE_URL=sqlite:///seo_audit.db
```
Tables are created automatically when the app starts.

## 5. Run the application
```bash
python app.py
```
Open `http://127.0.0.1:5000`.

## 6. Sample data
With the app environment configured:
```bash
python seed_demo.py
```
This inserts a clearly labelled synthetic `demo.example.com` report. It is sample data, not a real crawl. Visit the dashboard and open the sample report.

## 7. How the audit works
1. Validate URL and reject localhost/private/reserved IP targets.
2. Fetch robots.txt and check whether the audit bot is allowed to crawl each URL.
3. Crawl same-host HTML pages up to the configured limit.
4. Parse HTML using BeautifulSoup.
5. Run technical and on-page rules; each rule emits severity, details and recommendation.
6. Calculate a heuristic score and persist audit/page/finding records.
7. Render report and allow CSV export.

## Important technical limitations
- The score is a project heuristic for comphttps://chatbot-song-recommendation-system.onrender.com/aring audits in this app. It is **not** Google's score and does not predict ranking.
- Response time is a simple initial HTTP request measurement. It is not Core Web Vitals (LCP, INP, CLS). Use PageSpeed Insights / Lighthouse for lab and field performance data.
- A missing canonical tag is not automatically an error on every page; the recommendation is conditional.
- Word count is not a ranking threshold.
- The crawler does not execute JavaScript. It may miss content rendered client-side.
- It checks a robots meta tag but does not fully interpret every `X-Robots-Tag` response header.
- Search indexing status and search performance require authorized Google Search Console API access for a verified property. This app does not scrape Google results.
- AI recommendations in this starter are deterministic rule-based templates. For an LLM upgrade, send only the finding summary (not credentials or private page content) to a provider API and display the generated text as suggestions requiring human review.

## Safety and responsible crawling
Only scan sites you own or are authorized to test. Keep crawl limits low, respect robots.txt, avoid aggressive concurrency and review the site's terms. This educational implementation blocks obvious private IP destinations, but production-grade SSRF protection should also revalidate every redirect destination and pin validated DNS/IP results to prevent DNS rebinding. Do not expose this app as a public unauthenticated scanning service.

## Suggested extensions
1. Add PageSpeed Insights API for LCP, INP, CLS and Lighthouse diagnostics.
2. Add Google Search Console OAuth for verified-property search analytics and indexing insights.
3. Add duplicate title/meta detection across crawled pages.
4. Add broken internal link checks and redirect-chain reporting.
5. Add background jobs (Celery/RQ) and scan progress updates.
6. Add user login, audit ownership and role-based access control.
7. Add LLM-generated executive summaries with human review and API-key protection.

## Interview explanation (60–90 seconds)
“I developed an AI-assisted Technical SEO Audit System using Python Flask, MySQL, BeautifulSoup and Bootstrap. A user submits a website URL and selects a crawl limit. The backend validates the URL, checks robots.txt, crawls same-domain HTML pages and extracts metadata such as title, description, H1, canonical, robots directives, image alt text and response time. A rule engine categorizes findings into Critical, Warning and Info and generates recommended actions. SQLAlchemy stores audit, page and finding records in MySQL. The dashboard visualizes the audit score and issue distribution, while users can export findings as CSV. The score is a transparent heuristic, not a Google ranking metric. Future improvements include PageSpeed Insights, Search Console integration, background crawling and an LLM-based explanation layer.”

## Common interview questions
**Why Flask?** Lightweight, simple routing and easy integration with Python crawling libraries.

**Why BeautifulSoup?** It parses HTML efficiently and makes it straightforward to extract metadata and links.

**Why MySQL?** Relational structure suits audits, pages and multiple findings with clear foreign-key relationships.

**How do you avoid crawling the whole internet?** Restrict to the submitted host, apply a page cap, check robots.txt and use timeouts and delays.

**Is the SEO score from Google?** No. It is an explainable project-specific heuristic. Google does not provide this score.

**How would you make performance checks accurate?** Integrate PageSpeed Insights API or Lighthouse and store LCP, INP, CLS and diagnostic data separately.

**How would you get indexing information?** OAuth with Google Search Console for a property the user has permission to access; do not scrape search results.

**What is the AI component?** In this starter, recommendations are generated by a deterministic rule engine. A future LLM layer can summarize findings, explain impact and propose prioritized fixes, with human review.

## Resume description
**AI-Assisted Technical SEO Audit System | Python, Flask, MySQL, BeautifulSoup, Bootstrap**
- Built a same-domain website crawler to inspect technical SEO elements across configurable page limits.
- Implemented rule-based detection for metadata, headings, canonical, robots directives, HTTPS, mobile viewport and image accessibility issues.
- Designed relational storage for audit history, page metrics and prioritized findings using Flask-SQLAlchemy and MySQL.
- Created an interactive dashboard with audit summaries, issue visualization and CSV report export.
