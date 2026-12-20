import csv, io, re
from models import Recipient
from extensions import db

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")

def import_recipients(raw: bytes):
    if len(raw) > 5 * 1024 * 1024:
        raise ValueError("CSV file exceeds 5 MB limit")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError("CSV must be UTF-8 encoded")
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames or not {"email", "name"}.issubset({h.strip().lower() for h in reader.fieldnames}):
        raise ValueError("CSV must contain email and name columns")
    added = skipped = invalid = 0
    for row in reader:
        normalized = {str(k).strip().lower(): (v or "").strip() for k, v in row.items() if k}
        email = normalized.get("email", "").lower()
        name = normalized.get("name", "")[:200]
        if not email and not name:
            continue
        if not EMAIL_RE.match(email):
            invalid += 1
            continue
        existing = Recipient.query.filter_by(email=email).first()
        if existing:
            skipped += 1
            continue
        db.session.add(Recipient(email=email, name=name))
        added += 1
    db.session.commit()
    return {"added": added, "skipped": skipped, "invalid": invalid}
