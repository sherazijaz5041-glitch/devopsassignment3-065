import os
import re
import sqlite3
from datetime import datetime
from urllib.parse import urlparse

from flask import Flask, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "fa23-bse-065-portal-secret")

DB_PATH = os.environ.get("PORTAL_DB_PATH", os.path.join(os.path.dirname(__file__), "submissions.db"))

REG_NO_PATTERN = re.compile(r"^[A-Za-z]{2}\d{2}-[A-Za-z]{3}-\d{3}$")


def get_db_connection(db_path: str | None = None) -> sqlite3.Connection:
    path = db_path or app.config.get("DATABASE", DB_PATH)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str | None = None) -> None:
    conn = get_db_connection(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS submissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_name TEXT NOT NULL,
                reg_no TEXT NOT NULL,
                assignment_title TEXT NOT NULL,
                submission_url TEXT NOT NULL,
                submitted_at TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def is_valid_url(value: str) -> bool:
    if not value or any(ch.isspace() for ch in value):
        return False
    parsed = urlparse(value)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc) and "." in parsed.netloc


def validate_submission(
    student_name: str,
    reg_no: str,
    assignment_title: str,
    submission_url: str,
) -> list[str]:
    errors: list[str] = []

    if not student_name.strip():
        errors.append("Student name is required.")
    if not reg_no.strip():
        errors.append("Registration number is required.")
    elif not REG_NO_PATTERN.match(reg_no.strip()):
        errors.append("Registration number must match format FA23-BSE-065.")
    if not assignment_title.strip():
        errors.append("Assignment title is required.")
    if not submission_url.strip():
        errors.append("Submission URL is required.")
    elif not is_valid_url(submission_url.strip()):
        errors.append("Submission URL must be a valid http:// or https:// URL.")

    return errors


@app.route("/", methods=["GET"])
def index():
    init_db()
    conn = get_db_connection()
    try:
        rows = conn.execute(
            "SELECT id, student_name, reg_no, assignment_title, submission_url, submitted_at "
            "FROM submissions ORDER BY id DESC"
        ).fetchall()
    finally:
        conn.close()
    return render_template("index.html", submissions=rows, errors=[], form_data={})


@app.route("/submit", methods=["POST"])
def submit():
    init_db()
    student_name = request.form.get("student_name", "").strip()
    reg_no = request.form.get("reg_no", "").strip().upper()
    assignment_title = request.form.get("assignment_title", "").strip()
    submission_url = request.form.get("submission_url", "").strip()

    form_data = {
        "student_name": student_name,
        "reg_no": reg_no,
        "assignment_title": assignment_title,
        "submission_url": submission_url,
    }

    errors = validate_submission(student_name, reg_no, assignment_title, submission_url)
    if errors:
        conn = get_db_connection()
        try:
            rows = conn.execute(
                "SELECT id, student_name, reg_no, assignment_title, submission_url, submitted_at "
                "FROM submissions ORDER BY id DESC"
            ).fetchall()
        finally:
            conn.close()
        return render_template("index.html", submissions=rows, errors=errors, form_data=form_data), 400

    conn = get_db_connection()
    try:
        conn.execute(
            "INSERT INTO submissions (student_name, reg_no, assignment_title, submission_url, submitted_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                student_name,
                reg_no,
                assignment_title,
                submission_url,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )
        conn.commit()
    finally:
        conn.close()

    flash("Submission saved successfully.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=False)
