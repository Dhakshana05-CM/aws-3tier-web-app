"""
Employee Directory - 3-Tier AWS Project
App Tier (Backend) - Flask + MySQL

Architecture:
  Web Tier   -> Application Load Balancer -> EC2 Auto Scaling Group (this app)
  App Tier   -> This Flask app (runs on EC2 instances in private subnet)
  DB Tier    -> RDS MySQL (private subnet, only accessible from App Tier SG)
"""

import os
import pymysql
from flask import Flask, render_template, request, redirect, url_for, jsonify

app = Flask(__name__)

# --- DB Config (pulled from environment variables set on the EC2 instance) ---
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_USER = os.environ.get("DB_USER", "admin")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "changeme")
DB_NAME = os.environ.get("DB_NAME", "employee_directory")


def get_db_connection():
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=5,
    )


def init_db():
    """Create the employees table if it doesn't exist yet."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS employees (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    department VARCHAR(100) NOT NULL,
                    email VARCHAR(150) NOT NULL,
                    role VARCHAR(100) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
        conn.commit()
    finally:
        conn.close()


@app.route("/health")
def health():
    """Health check endpoint used by the Load Balancer target group."""
    try:
        conn = get_db_connection()
        conn.close()
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {e}"
    return jsonify({"status": "ok", "db": db_status}), 200


@app.route("/")
def index():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM employees ORDER BY created_at DESC")
            employees = cursor.fetchall()
    finally:
        conn.close()
    return render_template("index.html", employees=employees)


@app.route("/add", methods=["POST"])
def add_employee():
    name = request.form["name"]
    department = request.form["department"]
    email = request.form["email"]
    role = request.form["role"]

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO employees (name, department, email, role) VALUES (%s, %s, %s, %s)",
                (name, department, email, role),
            )
        conn.commit()
    finally:
        conn.close()
    return redirect(url_for("index"))


@app.route("/delete/<int:emp_id>")
def delete_employee(emp_id):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM employees WHERE id = %s", (emp_id,))
        conn.commit()
    finally:
        conn.close()
    return redirect(url_for("index"))


try:
    init_db()
except Exception as e:
    print("DB init failed:", e)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=80)
