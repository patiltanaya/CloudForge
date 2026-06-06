from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "cloudforge123"

# Database Create
def init_db():

    conn = sqlite3.connect("cloudforge.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_name TEXT,
        email TEXT,
        project_name TEXT,
        resource_type TEXT,
        environment TEXT,
        status TEXT,
        created_at TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        email TEXT UNIQUE,
        password TEXT,
        role TEXT
    )
    """)

    cursor.execute("SELECT * FROM users WHERE username='admin'")

    admin = cursor.fetchone()

    if not admin:
        cursor.execute("""
        INSERT INTO users(username,email,password,role)
        VALUES('admin','admin@gmail.com','admin123','admin')
        """)

    conn.commit()
    conn.close()
init_db()

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("cloudforge.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )

        user = cursor.fetchone()
        conn.close()

        if user:
            session["username"] = username
            return redirect("/")

        return render_template(
            "login.html",
            error="Invalid Username or Password"
        )

    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("cloudforge.db")
        cursor = conn.cursor()

        try:

            cursor.execute(
                """
                INSERT INTO users(username,email,password,role)
                VALUES(?,?,?,?)
                """,
                (username, email, password, "user")
            )

            conn.commit()
            conn.close()

            return redirect("/login")

        except Exception as e:

            conn.close()
            return str(e)

    return render_template("register.html")

@app.route("/admin", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin123":

            session["admin"] = "admin"

        return redirect("/admin/dashboard")

        return "Invalid Admin Credentials"

    return render_template("admin_login.html")
@app.route("/admin/dashboard")
def admin_dashboard():

    if "admin" not in session:
        return redirect("/admin")

    conn = sqlite3.connect("cloudforge.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM requests ORDER BY id DESC")
    requests_data = cursor.fetchall()

    cursor.execute(
        "SELECT COUNT(*) FROM requests WHERE status='Pending'"
    )
    pending_requests = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM requests WHERE status='Approved'"
    )
    approved_requests = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM requests WHERE status='Rejected'"
    )
    rejected_requests = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "admin_dashboard.html",
        requests_data=requests_data,
        pending_requests=pending_requests,
        approved_requests=approved_requests,
        rejected_requests=rejected_requests
    )

# Dashboard
@app.route("/")
def dashboard():

    if "username" not in session:
        return redirect("/login")

    conn = sqlite3.connect("cloudforge.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM requests")
    data = cursor.fetchall()

    total_requests = len(data)

    cursor.execute(
        "SELECT COUNT(*) FROM requests WHERE status='Pending'"
    )
    pending_requests = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM requests WHERE status='Approved'"
    )
    approved_requests = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM requests WHERE status='Rejected'"
    )
    rejected_requests = cursor.fetchone()[0]

    cursor.execute("""
    SELECT user_name, project_name, status, created_at
    FROM requests
    ORDER BY id DESC
    LIMIT 3
    """)

    recent_requests = cursor.fetchall()

    conn.close()

    return render_template(
        "index.html",
        total_requests=total_requests,
        pending_requests=pending_requests,
        approved_requests=approved_requests,
        rejected_requests=rejected_requests,
        recent_requests=recent_requests
    )

@app.route("/approve/<int:req_id>")
def approve_request(req_id):

    conn = sqlite3.connect("cloudforge.db")
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE requests SET status='Approved' WHERE id=?",
        (req_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/admin/dashboard")

@app.route("/logout")
def logout():

    session.clear()
    return redirect("/login")

@app.route("/admin/logout")
def admin_logout():

    session.pop("admin", None)

    return redirect("/admin")


@app.route("/reject/<int:req_id>")
def reject_request(req_id):

    conn = sqlite3.connect("cloudforge.db")
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE requests SET status='Rejected' WHERE id=?",
        (req_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/admin/dashboard")


# New Request Page
@app.route("/request", methods=["GET", "POST"])
def request_page():

    if "username" not in session:
        return redirect("/login")

    if request.method == "POST":
        user_name = request.form["user_name"]
        email = request.form["email"]
        project_name = request.form["project_name"]
        resource_type = request.form["resource_type"]
        environment = request.form["environment"]

        conn = sqlite3.connect("cloudforge.db")
        cursor = conn.cursor()

        cursor.execute("""
       INSERT INTO requests
        (user_name, email, project_name, resource_type, environment, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
        user_name,
        email,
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

    if "username" not in session:
        return redirect("/login")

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

    if "username" not in session:
        return redirect("/login")

    return render_template("inventory.html")



# Run App
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)