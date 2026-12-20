import json
from flask import Blueprint, request, jsonify, current_app
from extensions import db
from models import Campaign, EmailJob, Recipient, EmailTemplate, DailySendStat
from auth import require_admin
from services.csv_importer import import_recipients
from services.campaign_service import create_campaign, enqueue_campaign

api = Blueprint("api", __name__)

@api.get("/health")
def health():
    return jsonify({"ok": True})

@api.get("/api/status")
@require_admin
def status():
    counts = {s: EmailJob.query.filter_by(status=s).count() for s in ["queued","sending","retry_wait","sent","failed","cancelled"]}
    return jsonify({"recipients":{"total":Recipient.query.count(),"suppressed":Recipient.query.filter(Recipient.suppressed_at.isnot(None)).count()},
                    "campaigns":{"total":Campaign.query.count()},
                    "worker":{"sending_enabled":current_app.config["ENABLE_SENDING"]},"jobs":counts})

@api.post("/api/import-csv")
@require_admin
def import_csv():
    file = request.files.get("file")
    if not file:
        return jsonify({"error":"CSV file field 'file' is required"}), 400
    try:
        return jsonify(import_recipients(file.read()))
    except ValueError as exc:
        return jsonify({"error":str(exc)}), 400

@api.post("/api/campaigns")
@require_admin
def new_campaign():
    try:
        campaign = create_campaign(request.get_json(silent=True) or {})
        return jsonify({"campaign_id":campaign.id,"status":campaign.status}), 201
    except ValueError as exc:
        return jsonify({"error":str(exc)}), 400

@api.post("/api/campaigns/<int:campaign_id>/enqueue")
@require_admin
def enqueue(campaign_id):
    result = enqueue_campaign(campaign_id)
    return (jsonify(result), 200) if result is not None else (jsonify({"error":"Campaign not found"}), 404)

@api.post("/api/campaigns/<int:campaign_id>/start")
@require_admin
def start(campaign_id):
    campaign = db.session.get(Campaign, campaign_id)
    if not campaign: return jsonify({"error":"Campaign not found"}), 404
    campaign.status = "running"; db.session.commit()
    return jsonify({"status":campaign.status})

@api.post("/api/campaigns/<int:campaign_id>/pause")
@require_admin
def pause(campaign_id):
    campaign = db.session.get(Campaign, campaign_id)
    if not campaign: return jsonify({"error":"Campaign not found"}), 404
    campaign.status = "paused"; db.session.commit()
    return jsonify({"status":campaign.status})

@api.get("/api/campaigns/<int:campaign_id>")
@require_admin
def campaign_detail(campaign_id):
    campaign = db.session.get(Campaign, campaign_id)
    if not campaign: return jsonify({"error":"Campaign not found"}), 404
    jobs = EmailJob.query.filter_by(campaign_id=campaign_id).all()
    return jsonify({"id":campaign.id,"name":campaign.name,"subject":campaign.subject,"status":campaign.status,
                    "counts":{s:sum(j.status==s for j in jobs) for s in ["queued","sending","retry_wait","sent","failed","cancelled"]}})

@api.get("/api/dashboard/summary")
@require_admin
def dashboard_summary():
    from datetime import date
    today = DailySendStat.query.filter_by(day=date.today()).first()
    return jsonify({"all_time_sent":EmailJob.query.filter_by(status="sent").count(),
                    "all_time_failed":EmailJob.query.filter_by(status="failed").count(),
                    "sent_today":today.successful_count if today else 0,
                    "failed_today":today.failed_count if today else 0,
                    "daily_cap":current_app.config["MAX_SENDS_PER_DAY"]})

@api.get("/api/dashboard/history")
@require_admin
def dashboard_history():
    rows = DailySendStat.query.order_by(DailySendStat.day.desc()).limit(90).all()
    return jsonify([{"date":r.day.isoformat(),"sent":r.successful_count,"failed":r.failed_count} for r in rows])

@api.get("/api/templates")
@require_admin
def templates():
    return jsonify([{"id":t.id,"subject":t.subject,"body_text":t.body_text} for t in EmailTemplate.query.order_by(EmailTemplate.id.desc()).all()])

@api.post("/api/templates")
@require_admin
def create_template():
    data=request.get_json(silent=True) or {}
    if not data.get("subject") or not data.get("body_text"):
        return jsonify({"error":"subject and body_text are required"}),400
    t=EmailTemplate(subject=data["subject"],body_text=data["body_text"]); db.session.add(t); db.session.commit()
    return jsonify({"id":t.id}),201

@api.put("/api/templates/<int:template_id>")
@require_admin
def update_template(template_id):
    t=db.session.get(EmailTemplate,template_id)
    if not t:return jsonify({"error":"Template not found"}),404
    data=request.get_json(silent=True) or {}
    t.subject=data.get("subject",t.subject); t.body_text=data.get("body_text",t.body_text); db.session.commit()
    return jsonify({"id":t.id,"updated":True})

@api.delete("/api/templates/<int:template_id>")
@require_admin
def delete_template(template_id):
    t=db.session.get(EmailTemplate,template_id)
    if not t:return jsonify({"error":"Template not found"}),404
    db.session.delete(t); db.session.commit()
    return jsonify({"deleted":True})
