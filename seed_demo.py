"""Insert a clearly labelled demo audit so the dashboard has sample data."""
import json
from app import app
from models import db, Audit, PageResult, Finding

with app.app_context():
    if Audit.query.filter_by(website="https://demo.example.com").first():
        print("Demo data already exists.")
    else:
        a = Audit(website="https://demo.example.com", pages_crawled=2, score=76,
                  status="sample", summary=json.dumps({"critical":1,"warning":3,"info":2,"pages":2}))
        db.session.add(a); db.session.flush()
        p1 = PageResult(audit_id=a.id, url="https://demo.example.com/", status_code=200,
                        title="Demo Home", meta_description="", h1_count=0, word_count=82,
                        canonical="", https=True, load_time=2.2)
        p2 = PageResult(audit_id=a.id, url="https://demo.example.com/about", status_code=200,
                        title="About Demo Company | Official Website", meta_description="Learn about the demo company.",
                        h1_count=1, word_count=240, canonical="https://demo.example.com/about",
                        https=True, load_time=0.8)
        db.session.add_all([p1,p2]); db.session.flush()
        db.session.add_all([
            Finding(audit_id=a.id,page_id=p1.id,category="On-page SEO",severity="Critical",
                    title="Missing page title",details="No HTML title element was found.",
                    recommendation="Add a unique descriptive title."),
            Finding(audit_id=a.id,page_id=p1.id,category="Content",severity="Warning",
                    title="Missing H1 heading",details="No H1 was found.",
                    recommendation="Add a clear primary heading."),
            Finding(audit_id=a.id,page_id=p1.id,category="On-page SEO",severity="Warning",
                    title="Missing meta description",details="No description was found.",
                    recommendation="Write a concise unique summary."),
            Finding(audit_id=a.id,page_id=p1.id,category="Performance",severity="Info",
                    title="Response time could improve",details="Sample response time is 2.2 seconds.",
                    recommendation="Review caching and server performance.")
        ])
        db.session.commit()
        print("Demo audit inserted.")
