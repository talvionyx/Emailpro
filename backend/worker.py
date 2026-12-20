from app import app
from services.queue_worker import run_worker

if __name__ == "__main__":
    run_worker(app)
