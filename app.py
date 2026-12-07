
import os
from functools import wraps

from dotenv import load_dotenv
from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, jsonify
)
from werkzeug.security import generate_password_hash, check_password_hash

from database import get_connection, init_db
from chatbot import get_bot_reply


# Load environment variables from .env
load_dotenv()

# Flask application configuration
app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise ValueError("FLASK_SECRET_KEY is missing from the .env file.")


# Login required decorator
def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


# Admin required decorator
def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))

        if session.get("role") != "admin":
            flash("Admin access is required.", "error")
            return redirect(url_for("dashboard"))

        return view(*args, **kwargs)
    return wrapped


# Home route
@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


# Login route
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_connection()
        cur = conn.cursor(dictionary=True)

        cur.execute(
            """SELECT id, username, password_hash, role, employee_id
               FROM users WHERE username=%s""",
            (username,)
        )

        user = cur.fetchone()

        cur.close()
        conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            session["employee_id"] = user["employee_id"]

            return redirect(url_for("dashboard"))

        flash("Invalid username or password.", "error")

    return render_template("login.html")


# Logout route
@app.route("/logout")
@login_required
def logout():
    session.clear()
    return redirect(url_for("login"))


# Dashboard route
@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)

    if session["role"] == "admin":
        cur.execute(
            """SELECT id, name, email, department, salary, leave_balance
               FROM employees ORDER BY id DESC"""
        )

        employees = cur.fetchall()

        cur.execute("SELECT COUNT(*) AS total FROM employees")
        total = cur.fetchone()["total"]

    else:
        cur.execute(
            """SELECT id, name, email, department, salary, leave_balance
               FROM employees WHERE id=%s""",
            (session.get("employee_id"),)
        )

        row = cur.fetchone()
        employees = [row] if row else []
        total = len(employees)

    cur.close()
    conn.close()

    return render_template(
        "dashboard.html",
        employees=employees,
        total=total
    )


# Add employee route (Admin only)
@app.route("/employees/add", methods=["GET", "POST"])
@admin_required
def add_employee():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        department = request.form.get("department", "").strip()
        salary = request.form.get("salary", "").strip()
        leave_balance = request.form.get("leave_balance", "20").strip()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not all([name, email, department, salary, username, password]):
            flash("Please complete all required fields.", "error")
            return render_template("employee_form.html", employee=None)

        try:
            salary_value = float(salary)
            leave_value = int(leave_balance)

            if salary_value < 0 or leave_value < 0:
                raise ValueError()

        except ValueError:
            flash(
                "Enter a valid non-negative salary and leave balance.",
                "error"
            )
            return render_template("employee_form.html", employee=None)

        conn = get_connection()
        cur = conn.cursor()

        try:
            cur.execute(
                """INSERT INTO employees
                   (name, email, department, salary, leave_balance)
                   VALUES (%s, %s, %s, %s, %s)""",
                (name, email, department, salary_value, leave_value)
            )

            employee_id = cur.lastrowid

            cur.execute(
                """INSERT INTO users
                   (username, password_hash, role, employee_id)
                   VALUES (%s, %s, 'employee', %s)""",
                (
                    username,
                    generate_password_hash(password),
                    employee_id
                )
            )

            conn.commit()

            flash("Employee and login account created.", "success")
            return redirect(url_for("dashboard"))

        except Exception:
            conn.rollback()
            flash(
                "Could not add employee. Check that email and username are unique.",
                "error"
            )

        finally:
            cur.close()
            conn.close()

    return render_template("employee_form.html", employee=None)


# Edit employee route (Admin only)
@app.route("/employees/<int:employee_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_employee(employee_id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)

    cur.execute(
        "SELECT * FROM employees WHERE id=%s",
        (employee_id,)
    )

    employee = cur.fetchone()

    if not employee:
        cur.close()
        conn.close()

        flash("Employee not found.", "error")
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        department = request.form.get("department", "").strip()

        try:
            salary = float(request.form.get("salary", ""))
            leave_balance = int(request.form.get("leave_balance", ""))

            if (
                not all([name, email, department])
                or salary < 0
                or leave_balance < 0
            ):
                raise ValueError()

        except ValueError:
            flash("Please enter valid employee details.", "error")

            cur.close()
            conn.close()

            return render_template(
                "employee_form.html",
                employee=employee
            )

        cur.execute(
            """UPDATE employees
               SET name=%s, email=%s, department=%s,
                   salary=%s, leave_balance=%s
               WHERE id=%s""",
            (
                name, email, department,
                salary, leave_balance, employee_id
            )
        )

        conn.commit()
        cur.close()
        conn.close()

        flash("Employee details updated.", "success")
        return redirect(url_for("dashboard"))

    cur.close()
    conn.close()

    return render_template(
        "employee_form.html",
        employee=employee
    )


# Delete employee route (Admin only)
@app.route("/employees/<int:employee_id>/delete", methods=["POST"])
@admin_required
def delete_employee(employee_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "DELETE FROM users WHERE employee_id=%s",
        (employee_id,)
    )

    cur.execute(
        "DELETE FROM employees WHERE id=%s",
        (employee_id,)
    )

    conn.commit()
    cur.close()
    conn.close()

    flash("Employee deleted.", "success")
    return redirect(url_for("dashboard"))


# HR Chatbot route
@app.route("/chat", methods=["POST"])
@login_required
def chat():
    data = request.get_json() or {}
    message = data.get("message", "")

    role = session.get("role")
    employee_id = session.get("employee_id")

    reply = get_bot_reply(message, role, employee_id)

    return jsonify({"reply": reply})


# Run application
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
