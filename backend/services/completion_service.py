from datetime import date, datetime, timezone
from extensions import db
from models import EmailJob, DailySendStat, NotificationLog
from services.slack_notifier import post_slack

FINAL = ["sent", "failed", "cancelled"]


def check_daily_completion(app):
    day = date.today()

    stat = DailySendStat.query.filter_by(day=day).first()

    if not stat:
        stat = DailySendStat(
            day=day,
            successful_count=0,
            failed_count=0
        )
        db.session.add(stat)
        db.session.flush()

    unfinished = EmailJob.query.filter(
        EmailJob.status.notin_(FINAL)
    ).count()

    all_finished = unfinished == 0

    limit_reached = (
        stat.successful_count >= app.config["MAX_SENDS_PER_DAY"]
    )

    if not all_finished and not limit_reached:
        return False

    stat = DailySendStat.query.filter_by(day=day).first()

    if not stat:
        stat = DailySendStat(
            day=day,
            successful_count=0,
            failed_count=0
        )
        db.session.add(stat)
        db.session.flush()

    log = NotificationLog.query.filter_by(
        day=day,
        notification_type="daily_completion"
    ).first()

    if log and log.status == "sent":
        return False

    webhook_url = app.config.get("SLACK_WEBHOOK_URL")

    if not webhook_url:
        return False

    if not log:
        log = NotificationLog(
            day=day,
            notification_type="daily_completion",
            status="pending"
        )
        db.session.add(log)
        db.session.commit()

    message = (
        f"Daily email sending completed — {day.isoformat()}\n"
        f"Successful: {stat.successful_count}\n"
        f"Failed: {stat.failed_count}\n"
        f"Total processed: "
        f"{stat.successful_count + stat.failed_count}\n"
        f"Sender: {app.config["GMAIL_ADDRESS"]}"
    )

    try:
        success = post_slack(webhook_url, message)

        if not success:
            log.status = "pending"
            log.last_error = "Slack notification delivery failed."
            db.session.commit()
            return False

        log.status = "sent"
        log.sent_at = datetime.now(timezone.utc)
        log.last_error = None
        db.session.commit()

        return True

    except Exception as exc:
        db.session.rollback()

        log = NotificationLog.query.filter_by(
            day=day,
            notification_type="daily_completion"
        ).first()

        if log:
            log.status = "pending"
            log.last_error = str(exc)[:1000]
            db.session.commit()

        return False
