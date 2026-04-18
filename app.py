from flask import Flask, render_template, request, url_for, session, redirect
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)

# 🔐 better than hardcoding a fixed string
app.secret_key = os.environ.get("SECRET_KEY", os.urandom(24))

DB_NAME = "clinic.db"


# ---------- DB ----------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS appointments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT NOT NULL,
        appointment_date TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()


init_db()


# ---------- HOME ----------
@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        date = request.form.get("date", "").strip()

        if not name or not phone or not date:
            return "All fields are required!", 400

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute("""
        INSERT INTO appointments (name, phone, appointment_date, created_at)
        VALUES (?, ?, ?, ?)
        """, (name, phone, date, now))

        conn.commit()
        conn.close()

        return render_template("success.html")

    return render_template("index.html")


# ---------- ADMIN ----------
@app.route("/admin", methods=["GET", "POST"])
def admin():

    # 🔐 Already logged in
    if session.get("admin_logged_in"):

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM appointments ORDER BY id DESC")
        rows = cursor.fetchall()
        conn.close()

        # 📅 today's date
        today = datetime.now().strftime("%Y-%m-%d")

        # FIXED: use appointment_date column (a[3])
        today_count = sum(1 for a in rows if a[3] == today)

        return render_template(
            "admin.html",
            appointments=rows,
            today_count=today_count
        )

    # 🔑 login attempt
    error = None

    if request.method == "POST":
        password = request.form.get("password")

        if password == "2318":
            session["admin_logged_in"] = True
            return redirect(url_for("admin"))
        else:
            error = "Wrong password ❌"

    return render_template("admin_login.html", error=error)


# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True)