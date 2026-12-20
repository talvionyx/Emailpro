from functools import wraps
from flask import request, jsonify, current_app

def require_admin(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        expected = current_app.config["ADMIN_TOKEN"]
        if not header.startswith("Bearer ") or not expected or header[7:] != expected:
            return jsonify({"error": "Unauthorized"}), 401
        return fn(*args, **kwargs)
    return wrapper
