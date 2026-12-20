def test_health_is_public(client):
    assert client.get("/health").status_code == 200

def test_protected_endpoint_requires_token(client):
    assert client.get("/api/status").status_code == 401

def test_status_with_token(client, auth):
    response=client.get("/api/status",headers=auth)
    assert response.status_code == 200
    assert response.json["jobs"]["queued"] == 0

def test_campaign_validation(client, auth):
    response=client.post("/api/campaigns",headers=auth,json={"name":"incomplete"})
    assert response.status_code == 400

def test_create_campaign_and_enqueue_is_idempotent(client, auth):
    csv=b"email,name\na@example.com,Avery\nb@example.com,Jordan\n"
    imported=client.post("/api/import-csv",headers=auth,data={"file":( __import__("io").BytesIO(csv),"recipients.csv")},content_type="multipart/form-data")
    assert imported.status_code == 200 and imported.json["added"] == 2
    data={"name":"Welcome","subject":"Hello","body_text":"Hi {{name}}","from_name":"Team"}
    created=client.post("/api/campaigns",headers=auth,json=data)
    campaign_id=created.json["campaign_id"]
    first=client.post(f"/api/campaigns/{campaign_id}/enqueue",headers=auth)
    second=client.post(f"/api/campaigns/{campaign_id}/enqueue",headers=auth)
    assert first.json["enqueued"] == 2
    assert second.json["enqueued"] == 0
    assert second.json["skipped"] == 2

def test_invalid_csv_columns(client, auth):
    response=client.post("/api/import-csv",headers=auth,data={"file":(__import__("io").BytesIO(b"address\na@example.com"),"bad.csv")},content_type="multipart/form-data")
    assert response.status_code == 400

def test_personalization(app):
    from services.queue_worker import personalize
    class R: name="Avery"; email="avery@example.com"
    assert personalize("Hi {{name}} {name} {{email}} {email}",R()) == "Hi Avery Avery avery@example.com avery@example.com"
