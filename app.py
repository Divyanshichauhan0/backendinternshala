import os
import re
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
import mysql.connector
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

from auth import admin_required, token_required
from db import get_db_connection

load_dotenv()
app = Flask(__name__)

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def json_error(message, status_code=400):
    return jsonify({"error": message}), status_code


@app.errorhandler(RuntimeError)
def handle_runtime_error(error):
    return json_error(str(error), 500)


def validate_register_payload(data):
    if not data:
        return "JSON body is required."
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    if not email or not password:
        return "Email and password are required."
    if not EMAIL_REGEX.match(email):
        return "Email format is invalid."
    if len(password) < 8:
        return "Password must be at least 8 characters."
    return None


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/tasks")
def tasks_page():
    return render_template("tasks.html")


@app.route("/api/v1/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)
    error = validate_register_payload(data)
    if error:
        return json_error(error, 400)

    email = data["email"].strip().lower()
    hashed_password = bcrypt.hashpw(
        data["password"].encode("utf-8"), bcrypt.gensalt()
    ).decode("utf-8")

    db = get_db_connection()
    cur = db.cursor()
    try:
        cur.execute(
            "INSERT INTO users (email, hashed_password, role) VALUES (%s, %s, %s)",
            (email, hashed_password, "user"),
        )
        db.commit()
        return jsonify({"message": "User registered successfully"}), 201
    except mysql.connector.IntegrityError:
        db.rollback()
        return json_error("Email already exists.", 409)
    except Exception:
        db.rollback()
        return json_error("Internal server error.", 500)
    finally:
        cur.close()
        db.close()


@app.route("/api/v1/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    if not email or not password:
        return json_error("Email and password are required.", 400)

    db = get_db_connection()
    cur = db.cursor(dictionary=True)
    try:
        cur.execute("SELECT id, email, hashed_password, role FROM users WHERE email=%s", (email,))
        user = cur.fetchone()
    finally:
        cur.close()
        db.close()

    if not user or not bcrypt.checkpw(
        password.encode("utf-8"), user["hashed_password"].encode("utf-8")
    ):
        return json_error("Invalid credentials.", 401)

    secret = os.getenv("JWT_SECRET_KEY")
    if not secret:
        return json_error("JWT secret is not configured on server.", 500)

    token = jwt.encode(
        {
            "user_id": user["id"],
            "role": user["role"],
            "exp": datetime.now(timezone.utc) + timedelta(hours=4),
        },
        secret,
        algorithm="HS256",
    )

    return jsonify({"token": token, "user": {"id": user["id"], "email": user["email"], "role": user["role"]}})


@app.route("/api/v1/tasks", methods=["POST"])
@token_required
def create_task(current_user):
    data = request.get_json(silent=True) or {}
    title = data.get("title", "").strip()
    description = data.get("description", "").strip()
    if not title:
        return json_error("Title is required.", 400)

    db = get_db_connection()
    cur = db.cursor()
    try:
        cur.execute(
            "INSERT INTO tasks (title, description, user_id) VALUES (%s, %s, %s)",
            (title, description, current_user["user_id"]),
        )
        task_id = cur.lastrowid
        db.commit()
        return jsonify({"id": task_id, "title": title, "description": description}), 201
    finally:
        cur.close()
        db.close()


@app.route("/api/v1/tasks", methods=["GET"])
@token_required
def list_tasks(current_user):
    db = get_db_connection()
    cur = db.cursor(dictionary=True)
    try:
        if current_user["role"] == "admin":
            cur.execute(
                "SELECT id, title, description, user_id, created_at FROM tasks ORDER BY id DESC"
            )
        else:
            cur.execute(
                "SELECT id, title, description, user_id, created_at FROM tasks WHERE user_id=%s ORDER BY id DESC",
                (current_user["user_id"],),
            )
        tasks = cur.fetchall()
        return jsonify(tasks)
    finally:
        cur.close()
        db.close()


@app.route("/api/v1/tasks/<int:task_id>", methods=["PUT"])
@token_required
@admin_required
def update_task(current_user, task_id):
    data = request.get_json(silent=True) or {}
    title = data.get("title", "").strip()
    description = data.get("description", "").strip()
    if not title:
        return json_error("Title is required.", 400)

    db = get_db_connection()
    cur = db.cursor(dictionary=True)
    try:
        cur.execute("SELECT id, user_id FROM tasks WHERE id=%s", (task_id,))
        task = cur.fetchone()
        if not task:
            return json_error("Task not found.", 404)
        cur.execute(
            "UPDATE tasks SET title=%s, description=%s WHERE id=%s",
            (title, description, task_id),
        )
        db.commit()
        return jsonify({"message": "Task updated successfully."})
    finally:
        cur.close()
        db.close()


@app.route("/api/v1/tasks/<int:task_id>", methods=["DELETE"])
@token_required
@admin_required
def delete_task(current_user, task_id):
    db = get_db_connection()
    cur = db.cursor(dictionary=True)
    try:
        cur.execute("SELECT id, user_id FROM tasks WHERE id=%s", (task_id,))
        task = cur.fetchone()
        if not task:
            return json_error("Task not found.", 404)
        cur.execute("DELETE FROM tasks WHERE id=%s", (task_id,))
        db.commit()
        return jsonify({"message": "Task deleted successfully."})
    finally:
        cur.close()
        db.close()


@app.route("/api/v1/admin/tasks", methods=["GET"])
@token_required
@admin_required
def admin_list_all_tasks(current_user):
    db = get_db_connection()
    cur = db.cursor(dictionary=True)
    try:
        cur.execute("SELECT id, title, description, user_id, created_at FROM tasks ORDER BY id DESC")
        tasks = cur.fetchall()
        return jsonify(tasks)
    finally:
        cur.close()
        db.close()


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1")

