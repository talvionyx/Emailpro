import time
from datetime import datetime, timezone, date, timedelta
from sqlalchemy import or_
from extensions import db
from models import EmailJob, Recipient, Campaign, SendAttempt, DailySendStat
from services.email_sender import send_email
from services.completion_service import check_daily_completion

def personalize(text, recipient):
    return (text.replace("{{name}}", recipient.name or "")
                .replace("{name}", recipient.name or "")
                .replace("{{email}}", recipient.email)
                .replace("{email}", recipient.email))

def process_one(app):
    with app.app_context():
        if not app.config["ENABLE_SENDING"]:
            return False
        now = datetime.now(timezone.utc)
        job = (EmailJob.query.join(Campaign, Campaign.id == EmailJob.campaign_id)
               .filter(EmailJob.status.in_(["queued", "retry_wait"]),
                       EmailJob.next_attempt_at <= now,
                       Campaign.status == "running")
               .order_by(EmailJob.id).with_for_update(skip_locked=True).first())
        if not job:
            check_daily_completion(app)
            return False
        campaign = db.session.get(Campaign, job.campaign_id)
        recipient = db.session.get(Recipient, job.recipient_id)
        if not campaign or not recipient or recipient.suppressed_at:
            job.status = "failed"
            job.last_error = "Campaign/recipient unavailable or recipient suppressed"
            db.session.commit()
            check_daily_completion(app)
            return True
        if campaign.status == "paused":
            return False
        day = date.today()
        stat = DailySendStat.query.filter_by(day=day).first()
        if not stat:
            stat = DailySendStat(day=day)
            db.session.add(stat)
            db.session.flush()
        if stat.successful_count >= app.config["MAX_SENDS_PER_DAY"]:
            db.session.commit()
            check_daily_completion(app)
            return False
        job.status = "sending"
        db.session.commit()
        try:
            send_email(app.config, recipient.email, recipient.name,
                       personalize(campaign.subject, recipient),
                       personalize(campaign.body_text, recipient), campaign.from_name)
            job = db.session.get(EmailJob, job.id)
            job.status = "sent"
            job.sent_at = datetime.now(timezone.utc)
            stat = DailySendStat.query.filter_by(day=day).first()
            stat.successful_count += 1
            db.session.add(SendAttempt(job_id=job.id, attempt_number=job.attempts + 1, result="sent"))
        except Exception as exc:
            job = db.session.get(EmailJob, job.id)
            job.attempts += 1
            job.last_error = str(exc)[:1000]
            retry_limit = app.config["MAX_RETRIES"]
            retryable = "not configured" not in str(exc).lower()
            result = "retry_wait" if retryable and job.attempts <= retry_limit else "failed"
            job.status = result
            if result == "retry_wait":
                job.next_attempt_at = datetime.now(timezone.utc) + timedelta(seconds=min(3600, 60 * (2 ** (job.attempts - 1))))
            else:
                stat = DailySendStat.query.filter_by(day=day).first()
                stat.failed_count += 1
            db.session.add(SendAttempt(job_id=job.id, attempt_number=job.attempts, result=result, error_text=str(exc)[:1000]))
        db.session.commit()
        check_daily_completion(app)
        return True

def run_worker(app):
    while True:
        did_work = process_one(app)
        time.sleep(app.config["SEND_DELAY_SECONDS"] if did_work else 5)
