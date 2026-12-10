import os, csv, io, json
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, make_response
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
from crawler import run_audit, validate_target
from models import db, Audit, PageResult, Finding

load_dotenv()
app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-this-secret")
db_url = os.getenv("DATABASE_URL", "sqlite:///seo_audit.db")
if db_url.startswith("mysql://"):
    db_url = db_url.replace("mysql://", "mysql+pymysql://", 1)
app.config["SQLALCHEMY_DATABASE_URI"] = db_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}
db.init_app(app)

with app.app_context():
    db.create_all()

@app.route("/")
def index():
    audits = Audit.query.order_by(Audit.created_at.desc()).limit(8).all()
    total = Audit.query.count()
    return render_template("index.html", audits=audits, total=total)

@app.route("/audit", methods=["POST"])
def create_audit():
    website = (request.form.get("website") or "").strip()
    try:
        max_pages = int(request.form.get("max_pages", 10))
        max_pages = max(1, min(max_pages, 30))
        target = validate_target(website)
        result = run_audit(target, max_pages=max_pages)
        audit = Audit(
            website=target, pages_crawled=len(result["pages"]),
            score=result["score"], status="completed",
            summary=json.dumps(result["summary"])
        )
        db.session.add(audit)
        db.session.flush()
        for p in result["pages"]:
            page = PageResult(
                audit_id=audit.id, url=p["url"], status_code=p.get("status_code"),
                title=p.get("title"), meta_description=p.get("meta_description"),
                h1_count=p.get("h1_count", 0), word_count=p.get("word_count", 0),
                canonical=p.get("canonical"), https=p.get("https", False),
                load_time=p.get("load_time", 0)
            )
            db.session.add(page)
            db.session.flush()
            for f in p.get("findings", []):
                db.session.add(Finding(
                    audit_id=audit.id, page_id=page.id,
                    category=f["category"], severity=f["severity"],
                    title=f["title"], details=f["details"], recommendation=f["recommendation"]
                ))
        db.session.commit()
        return redirect(url_for("report", audit_id=audit.id))
    except Exception as exc:
        db.session.rollback()
        flash(str(exc), "danger")
        return redirect(url_for("index"))

@app.route("/report/<int:audit_id>")
def report(audit_id):
    audit = Audit.query.get_or_404(audit_id)
    pages = PageResult.query.filter_by(audit_id=audit.id).all()
    findings = Finding.query.filter_by(audit_id=audit.id).order_by(
        Finding.severity.desc(), Finding.category.asc()
    ).all()
    summary = json.loads(audit.summary or "{}")
    counts = {
        "critical": sum(1 for f in findings if f.severity == "Critical"),
        "warning": sum(1 for f in findings if f.severity == "Warning"),
        "info": sum(1 for f in findings if f.severity == "Info")
    }
    return render_template("report.html", audit=audit, pages=pages, findings=findings,
                           summary=summary, counts=counts)

@app.route("/api/audits")
def api_audits():
    audits = Audit.query.order_by(Audit.created_at.desc()).limit(20).all()
    return jsonify([{"id":a.id, "website":a.website, "score":a.score,
                     "pages":a.pages_crawled, "created_at":a.created_at.isoformat()} for a in audits])

@app.route("/export/<int:audit_id>.csv")
def export_csv(audit_id):
    audit = Audit.query.get_or_404(audit_id)
    findings = Finding.query.filter_by(audit_id=audit.id).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["URL", "Category", "Severity", "Issue", "Details", "Recommendation"])
    for f in findings:
        writer.writerow([f.page.url if f.page else "", f.category, f.severity,
                         f.title, f.details, f.recommendation])
    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = f"attachment; filename=audit-{audit.id}-findings.csv"
    response.headers["Content-Type"] = "text/csv; charset=utf-8"
    return response

@app.route("/health")
def health():
    return jsonify({"status":"ok", "database": "connected"})

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1")
