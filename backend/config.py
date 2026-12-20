import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("APP_SECRET", "unsafe-local-secret")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///email_campaigns.db")
    if SQLALCHEMY_DATABASE_URI.startswith("postgres://"):
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace("postgres://", "postgresql://", 1)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "local-development-token-change-me")
    GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS", "")
    GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "")
    SEND_DELAY_SECONDS = int(os.getenv("SEND_DELAY_SECONDS", "60"))
    MAX_SENDS_PER_DAY = int(os.getenv("MAX_SENDS_PER_DAY", "100"))
    MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
    SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "")
    ENABLE_SENDING = os.getenv("ENABLE_SENDING", "false").lower() == "true"
