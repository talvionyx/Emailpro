from datetime import datetime, timezone
from extensions import db
from models import Campaign, Recipient, EmailJob, CampaignRecipient

def create_campaign(data):
    required = ["name", "subject", "body_text", "from_name"]
    if any(not isinstance(data.get(k), str) or not data[k].strip() for k in required):
        raise ValueError("name, subject, body_text, and from_name are required")
    campaign = Campaign(**{k: data[k].strip() for k in required})
    db.session.add(campaign)
    db.session.commit()
    return campaign

def enqueue_campaign(campaign_id):
    campaign = db.session.get(Campaign, campaign_id)
    if not campaign:
        return None
    added = skipped = 0
    recipients = Recipient.query.filter_by(suppressed_at=None).all()
    for recipient in recipients:
        exists = EmailJob.query.filter_by(campaign_id=campaign.id, recipient_id=recipient.id).first()
        if exists:
            skipped += 1
            continue
        db.session.add(EmailJob(campaign_id=campaign.id, recipient_id=recipient.id))
        db.session.add(CampaignRecipient(campaign_id=campaign.id, recipient_id=recipient.id))
        added += 1
    campaign.status = "queued" if added or skipped else "draft"
    db.session.commit()
    return {"enqueued": added, "skipped": skipped}
