from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Audit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    website = db.Column(db.String(500), nullable=False)
    pages_crawled = db.Column(db.Integer, default=0)
    score = db.Column(db.Integer, default=0)
    status = db.Column(db.String(30), default="completed")
    summary = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    pages = db.relationship("PageResult", backref="audit", cascade="all, delete-orphan")
    findings = db.relationship("Finding", backref="audit", cascade="all, delete-orphan")

class PageResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    audit_id = db.Column(db.Integer, db.ForeignKey("audit.id"), nullable=False)
    url = db.Column(db.String(2000), nullable=False)
    status_code = db.Column(db.Integer)
    title = db.Column(db.String(1000))
    meta_description = db.Column(db.Text)
    h1_count = db.Column(db.Integer, default=0)
    word_count = db.Column(db.Integer, default=0)
    canonical = db.Column(db.String(2000))
    https = db.Column(db.Boolean, default=False)
    load_time = db.Column(db.Float, default=0)
    findings = db.relationship("Finding", backref="page", cascade="all, delete-orphan")

class Finding(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    audit_id = db.Column(db.Integer, db.ForeignKey("audit.id"), nullable=False)
    page_id = db.Column(db.Integer, db.ForeignKey("page_result.id"))
    category = db.Column(db.String(80), nullable=False)
    severity = db.Column(db.String(20), nullable=False)
    title = db.Column(db.String(250), nullable=False)
    details = db.Column(db.Text)
    recommendation = db.Column(db.Text)
