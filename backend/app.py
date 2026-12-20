from flask import Flask, jsonify
from config import Config
from extensions import db
from routes import api

def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    db.init_app(app)
    app.register_blueprint(api)
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({"error":"Internal server error"}),500
    with app.app_context():
        db.create_all()
    return app

app = create_app()

if __name__ == "__main__":
    app.run(host=Config.HOST if hasattr(Config,"HOST") else "127.0.0.1",
            port=int(__import__("os").getenv("PORT","8000")), debug=False)
