import ipaddress, socket, time, re
from collections import deque
from urllib.parse import urljoin, urlparse, urldefrag
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

USER_AGENT = "LearningHubSEOAuditBot/1.0 (+local educational audit)"
TIMEOUT = 12
MAX_RESPONSE_BYTES = 2_000_000

def validate_target(value):
    if not value:
        raise ValueError("Please enter a website URL.")
    if "://" not in value:
        value = "https://" + value
    parsed = urlparse(value)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("Enter a valid http:// or https:// website URL.")
    host = parsed.hostname.lower()
    if host in ("localhost",) or host.endswith(".local"):
        raise ValueError("Local/private hosts are not allowed.")
    try:
        addresses = socket.getaddrinfo(host, None)
        for item in addresses:
            ip = ipaddress.ip_address(item[4][0])
            if not ip.is_global:
                raise ValueError("Private, local, or reserved IP addresses are not allowed.")
    except socket.gaierror:
        raise ValueError("The website host could not be resolved.")
    return parsed.geturl().rstrip("/")

def same_site(url, root_host):
    try:
        return urlparse(url).hostname == root_host
    except Exception:
        return False

def get_robots(root, session):
    rp = RobotFileParser()
    rp.set_url(urljoin(root + "/", "robots.txt"))
    try:
        r = session.get(rp.url, timeout=TIMEOUT)
        if r.status_code == 200:
            rp.parse(r.text.splitlines())
        else:
            rp.parse([])
    except requests.RequestException:
        rp.parse([])
    return rp

def add_finding(items, category, severity, title, details, recommendation):
    items.append({"category":category, "severity":severity, "title":title,
                  "details":details, "recommendation":recommendation})

def analyze_page(url, response, elapsed):
    soup = BeautifulSoup(response.text, "html.parser")
    findings = []
    title_tag = soup.title
    title = title_tag.get_text(" ", strip=True) if title_tag else ""
    desc_tag = soup.find("meta", attrs={"name": re.compile("^description$", re.I)})
    description = (desc_tag.get("content") or "").strip() if desc_tag else ""
    h1s = soup.find_all("h1")
    canonical_tag = soup.find("link", rel=lambda x: x and "canonical" in x)
    canonical = canonical_tag.get("href", "") if canonical_tag else ""
    text = soup.get_text(" ", strip=True)
    words = len(re.findall(r"\b[\w'-]+\b", text))
    robots = soup.find("meta", attrs={"name": re.compile("^robots$", re.I)})
    robots_content = (robots.get("content") or "").lower() if robots else ""

    if response.status_code >= 400:
        add_finding(findings, "Crawlability", "Critical", "HTTP error response",
                    f"Page returned HTTP {response.status_code}.",
                    "Fix the server response, restore the page, or redirect it to the most relevant live URL.")
    if not title:
        add_finding(findings, "On-page SEO", "Critical", "Missing page title",
                    "No HTML title element was found.",
                    "Add a unique, descriptive title that clearly summarizes the page topic.")
    elif len(title) < 30 or len(title) > 60:
        add_finding(findings, "On-page SEO", "Warning", "Title length needs review",
                    f"Title contains {len(title)} characters.",
                    "Review the title for clarity and avoid truncation; 30–60 characters is a practical editorial guideline, not a Google rule.")
    if not description:
        add_finding(findings, "On-page SEO", "Warning", "Missing meta description",
                    "No meta description was found.",
                    "Write a unique, useful summary that encourages a relevant search-result click.")
    elif len(description) > 160:
        add_finding(findings, "On-page SEO", "Info", "Long meta description",
                    f"Description contains {len(description)} characters.",
                    "Consider making the snippet concise while preserving the page's main value.")
    if len(h1s) == 0:
        add_finding(findings, "Content", "Warning", "Missing H1 heading",
                    "No H1 heading was found.",
                    "Add a clear primary heading that describes the page's main subject.")
    elif len(h1s) > 1:
        add_finding(findings, "Content", "Info", "Multiple H1 headings",
                    f"Found {len(h1s)} H1 headings.",
                    "Review heading structure so the main page topic is clear and headings are logically nested.")
    if not canonical:
        add_finding(findings, "Indexability", "Warning", "Missing canonical URL",
                    "No rel=canonical link was found.",
                    "Add a canonical only when a preferred URL needs to be declared; ensure it points to the correct absolute URL.")
    if "noindex" in robots_content:
        add_finding(findings, "Indexability", "Critical", "Page contains noindex directive",
                    f"Robots meta content: {robots_content}",
                    "If this page should appear in search, remove the unintended noindex directive.")
    if not urlparse(url).scheme == "https":
        add_finding(findings, "Security", "Warning", "Page uses HTTP",
                    "The audited URL is not using HTTPS.",
                    "Serve the page over HTTPS and redirect HTTP variants to the secure canonical URL.")
    if words < 150:
        add_finding(findings, "Content", "Info", "Low visible text volume",
                    f"Approximately {words} words were detected.",
                    "Check whether the page satisfies search intent. Add genuinely useful content where needed; there is no universal minimum word count.")
    viewport = soup.find("meta", attrs={"name": re.compile("^viewport$", re.I)})
    if not viewport:
        add_finding(findings, "Mobile", "Warning", "Missing viewport meta tag",
                    "No viewport meta tag was found.",
                    "Add a responsive viewport declaration to support mobile rendering.")
    images = soup.find_all("img")
    missing_alt = sum(1 for img in images if img.get("alt") is None)
    if missing_alt:
        add_finding(findings, "Accessibility", "Warning", "Images missing alt attributes",
                    f"{missing_alt} of {len(images)} images have no alt attribute.",
                    "Add meaningful alt text to informative images; use empty alt text for decorative images.")
    if elapsed > 3:
        add_finding(findings, "Performance", "Warning", "Slow server response",
                    f"Initial request took {elapsed:.2f} seconds.",
                    "Measure server response time and optimize hosting, caching, database queries, and critical assets.")
    elif elapsed > 1.5:
        add_finding(findings, "Performance", "Info", "Response time could improve",
                    f"Initial request took {elapsed:.2f} seconds.",
                    "Review caching and server-side performance. This is a simple request-time measurement, not a Core Web Vitals test.")
    return {
        "url":url, "status_code":response.status_code, "title":title,
        "meta_description":description, "h1_count":len(h1s), "word_count":words,
        "canonical":canonical, "https":url.startswith("https://"),
        "load_time":round(elapsed, 3), "findings":findings
    }

def run_audit(target, max_pages=10):
    parsed = urlparse(target)
    root = f"{parsed.scheme}://{parsed.netloc}"
    host = parsed.hostname
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT, "Accept":"text/html,application/xhtml+xml"})
    robots = get_robots(root, session)
    queue = deque([target])
    visited, pages = set(), []
    while queue and len(pages) < max_pages:
        url = urldefrag(queue.popleft())[0]
        if url in visited or not same_site(url, host):
            continue
        visited.add(url)
        try:
            if not robots.can_fetch(USER_AGENT, url):
                continue
            start = time.perf_counter()
            response = session.get(url, timeout=TIMEOUT, allow_redirects=True,
                                   stream=True)
            content = response.raw.read(MAX_RESPONSE_BYTES + 1, decode_content=True)
            elapsed = time.perf_counter() - start
            if len(content) > MAX_RESPONSE_BYTES:
                continue
            content_type = response.headers.get("Content-Type", "")
            if "text/html" not in content_type.lower():
                continue
            response._content = content
            page = analyze_page(response.url, response, elapsed)
            pages.append(page)
            soup = BeautifulSoup(response.text, "html.parser")
            for a in soup.find_all("a", href=True):
                link = urldefrag(urljoin(response.url, a["href"]))[0]
                p = urlparse(link)
                if p.scheme in ("http","https") and same_site(link, host) and link not in visited:
                    if not p.path.lower().endswith((".pdf",".jpg",".jpeg",".png",".gif",".zip",".xml")):
                        queue.append(link)
            time.sleep(0.25)
        except requests.RequestException:
            continue

    if not pages:
        raise ValueError("No crawlable HTML pages were found. Check the URL, robots.txt, and server availability.")
    all_findings = [f for p in pages for f in p["findings"]]
    weights = {"Critical": 5, "Warning": 2, "Info": 0.5}
    penalty = sum(weights.get(f["severity"], 0) for f in all_findings)
    possible = max(1, len(pages) * 12)
    score = max(0, min(100, round(100 - (penalty / possible * 100))))
    summary = {
        "critical":sum(1 for f in all_findings if f["severity"]=="Critical"),
        "warning":sum(1 for f in all_findings if f["severity"]=="Warning"),
        "info":sum(1 for f in all_findings if f["severity"]=="Info"),
        "pages":len(pages)
    }
    return {"pages":pages, "score":score, "summary":summary}
