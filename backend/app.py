import os

import mysql.connector
from flask import Flask, jsonify, request

app = Flask(__name__)

def get_database_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "mysql"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "appuser"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "company"),
        connection_timeout=5,
    )


@app.get("/health")
def health():
    return jsonify({"status": "healthy", "service": "backend"})


@app.get("/ready")
def readiness():
    try:
        with get_database_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        return jsonify({"status": "ready", "database": "connected"})
    except mysql.connector.Error:
        return jsonify({"status": "not ready", "database": "disconnected"}), 503


@app.route("/")
def home():
    return jsonify({
        "message": "Docker Three-Tier Network Project",
        "status": "Backend is running",
        "endpoints": ["GET /", "GET /health", "GET /ready", "GET /db", "POST /employees"],
    })

@app.route("/db")
def database():
    try:
        with get_database_connection() as connection:
            with connection.cursor(dictionary=True) as cursor:
                cursor.execute("SELECT id, name FROM employees ORDER BY id")
                records = cursor.fetchall()
        return jsonify({"database": "connected", "employees": records})
    except mysql.connector.Error:
        return jsonify({"database": "disconnected", "error": "Unable to read employee data"}), 503


@app.post("/employees")
def add_employee():
    payload = request.get_json(silent=True) or {}
    name = str(payload.get("name", "")).strip()

    if not name:
        return jsonify({"error": "Employee name is required"}), 400
    if len(name) > 100:
        return jsonify({"error": "Employee name must be 100 characters or fewer"}), 400

    try:
        with get_database_connection() as connection:
            with connection.cursor(dictionary=True) as cursor:
                cursor.execute("INSERT INTO employees (name) VALUES (%s)", (name,))
                connection.commit()
                employee_id = cursor.lastrowid
                cursor.execute("SELECT id, name FROM employees WHERE id = %s", (employee_id,))
                employee = cursor.fetchone()
        return jsonify({"employee": employee}), 201
    except mysql.connector.Error:
        return jsonify({"error": "Unable to add employee"}), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)