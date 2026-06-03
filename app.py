from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)

# Database Create
def init_db():
    conn = sqlite3.connect("cloudforge.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_name TEXT,
        resource_type TEXT,
        environment TEXT,
        status TEXT,
        created_at TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()


# Dashboard
@app.route("/")
def dashboard():

    conn = sqlite3.connect("cloudforge.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM requests")
    data = cursor.fetchall()

    total_requests = len(data)

    cursor.execute("""
    SELECT project_name, resource_type, created_at
    FROM requests
    ORDER BY id DESC
    LIMIT 3
    """)

    recent_requests = cursor.fetchall()

    conn.close()

    return render_template(
        "index.html",
        total_requests=total_requests,
        recent_requests=recent_requests
    )


# New Request Page
@app.route("/request", methods=["GET", "POST"])
def request_page():

    if request.method == "POST":

        project_name = request.form["project_name"]
        resource_type = request.form["resource_type"]
        environment = request.form["environment"]

        conn = sqlite3.connect("cloudforge.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO requests
        (project_name, resource_type, environment, status, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            project_name,
            resource_type,
            environment,
            "Pending",
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        conn.commit()
        conn.close()

        return redirect("/history")

    return render_template("request.html")


# History Page
@app.route("/history")
def history():

    conn = sqlite3.connect("cloudforge.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM requests")
    requests_data = cursor.fetchall()

    conn.close()

    return render_template(
        "history.html",
        requests_data=requests_data
    )


# Inventory Page
@app.route("/inventory")
def inventory():

    return render_template("inventory.html")


# Run App
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)