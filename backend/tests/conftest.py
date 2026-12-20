import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pytest
from app import create_app
from extensions import db

@pytest.fixture()
def app():
    app = create_app({"TESTING":True,"SQLALCHEMY_DATABASE_URI":"sqlite://",
                      "ADMIN_TOKEN":"test-token","ENABLE_SENDING":False})
    with app.app_context():
        db.drop_all(); db.create_all()
        yield app
        db.session.remove(); db.drop_all()

@pytest.fixture()
def client(app):
    return app.test_client()

@pytest.fixture()
def auth():
    return {"Authorization":"Bearer test-token"}
