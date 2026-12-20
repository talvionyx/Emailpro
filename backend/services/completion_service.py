from datetime import date, datetime, timezone
from extensions import db
from models import EmailJob, DailySendStat, NotificationLog
from services.slack_notifier import post_slack

FINAL = ["sent", "failed", "cancelled"]

def check_daily_completion(app):
    day = date.today()
    unfinished = EmailJob.query.filter(EmailJob.status.notin_(FINAL)).count()
    if unfinished:
        return False
    stat = DailySendStat.query.filter_by(day=day).first()
    if not stat:
        stat = DailySendStat(day=day, successful_count=0, failed_count=0)
        db.session.add(stat)
        db.session.flush()
    log = NotificationLog.query.filter_by(day=day, notification_type="daily_completion").first()
    if log and log.status == "sent":
        return False
    if not app.config["SLACK_WEBHOOK_URL"]:
        return False
    if not log:
        log = NotificationLog(day=day, notification_type="daily_completion", status="pending")
        db.session.add(log)
        db.session.commit()
    message = (f"Daily email sending completed — {day.isoformat()}\n"
               f"Successful: {stat.successful_count}\nFailed: {stat.failed_count}\n"
               f"Total processed: {stat.successful_count + stat.failed_count}")
    try:
        post_slack(app.config["SLACK_WEBHOOK_URL"], message)
        log.status = "sent"
        log.sent_at = datetime.now(timezone.utc)
        log.last_error = None
        db.session.commit()
        return True
    except Exception as exc:
        log.status = "pending"
        log.last_error = str(exc)[:1000]
        db.session.commit()
        return False
