from datetime import datetime, timezone, date
from extensions import db

def utcnow():
    return datetime.now(timezone.utc)

class Recipient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(320), unique=True, nullable=False, index=True)
    name = db.Column(db.String(200), nullable=False, default="")
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    suppressed_at = db.Column(db.DateTime(timezone=True))

class Campaign(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    subject = db.Column(db.String(500), nullable=False)
    body_text = db.Column(db.Text, nullable=False)
    from_name = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(30), default="draft", nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

class CampaignRecipient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    campaign_id = db.Column(db.Integer, db.ForeignKey("campaign.id"), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey("recipient.id"), nullable=False)
    status = db.Column(db.String(30), default="queued", nullable=False)
    __table_args__ = (db.UniqueConstraint("campaign_id", "recipient_id"),)

class EmailJob(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    campaign_id = db.Column(db.Integer, db.ForeignKey("campaign.id"), nullable=False, index=True)
    recipient_id = db.Column(db.Integer, db.ForeignKey("recipient.id"), nullable=False)
    status = db.Column(db.String(30), default="queued", nullable=False, index=True)
    attempts = db.Column(db.Integer, default=0, nullable=False)
    next_attempt_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False, index=True)
    last_error = db.Column(db.Text)
    sent_at = db.Column(db.DateTime(timezone=True))
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    __table_args__ = (db.UniqueConstraint("campaign_id", "recipient_id"),)

class SendAttempt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("email_job.id"), nullable=False)
    attempt_number = db.Column(db.Integer, nullable=False)
    result = db.Column(db.String(30), nullable=False)
    error_text = db.Column(db.Text)
    attempted_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

class DailySendStat(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    day = db.Column(db.Date, unique=True, nullable=False, default=date.today)
    successful_count = db.Column(db.Integer, default=0, nullable=False)
    failed_count = db.Column(db.Integer, default=0, nullable=False)

class NotificationLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    day = db.Column(db.Date, nullable=False)
    notification_type = db.Column(db.String(50), nullable=False, default="daily_completion")
    status = db.Column(db.String(30), nullable=False, default="pending")
    sent_at = db.Column(db.DateTime(timezone=True))
    last_error = db.Column(db.Text)
    __table_args__ = (db.UniqueConstraint("day", "notification_type"),)

class EmailTemplate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    subject = db.Column(db.String(500), nullable=False)
    body_text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
