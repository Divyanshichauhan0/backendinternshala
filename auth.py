import os
from functools import wraps

import jwt
from flask import jsonify, request

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        parts = auth_header.split(" ", 1)
        token = parts[1].strip() if len(parts) == 2 and parts[0].lower() == "bearer" else None
        if not token:
            return jsonify({"error": "Token is missing."}), 401

        secret = os.getenv("JWT_SECRET_KEY")
        if not secret:
            return jsonify({"error": "JWT secret is not configured on server."}), 500
        try:
            data = jwt.decode(token, secret, algorithms=["HS256"])
            current_user = {"user_id": data["user_id"], "role": data.get("role", "user")}
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token has expired."}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Token is invalid."}), 401
        return f(current_user, *args, **kwargs)

    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(current_user, *args, **kwargs):
        if current_user["role"] != "admin":
            return jsonify({"error": "Admin access required."}), 403
        return f(current_user, *args, **kwargs)

    return decorated
