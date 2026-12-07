
from database import get_connection


def get_employee_details(employee_id):
    """Fetch logged-in employee information from MySQL."""

    if not employee_id:
        return None

    conn = get_connection()
    cur = conn.cursor(dictionary=True)

    try:
        cur.execute(
            """
            SELECT name, email, department, salary, leave_balance
            FROM employees
            WHERE id = %s
            """,
            (employee_id,)
        )

        return cur.fetchone()

    finally:
        cur.close()
        conn.close()


def get_bot_reply(message, role, employee_id):

    text = message.lower().strip()

    # Greeting
    if any(word in text.split() for word in ["hello", "hi", "hey"]):
        return (
            "Hello! 👋 Welcome to PeopleDesk HR Support. "
            "You can ask me about your department, salary, "
            "leave balance, attendance or holidays."
        )

    # Thank you
    if "thank" in text:
        return "You're welcome! 😊 Let me know if you have another HR question."

    # Attendance
    if "attendance" in text or "present" in text:
        return (
            "Attendance tracking is not included in this demo yet. "
            "Please contact HR for attendance information."
        )

    # Holidays
    if "holiday" in text:
        return (
            "Please refer to your company's official holiday calendar "
            "or contact HR for holiday information."
        )

    # Leave balance
    if "leave" in text and any(
        word in text for word in ["balance", "remaining", "left", "many", "my"]
    ):
        if (role or "").lower() == "employee":
            employee = get_employee_details(employee_id)

            if employee:
                return (
                    f"Hello {employee['name']}! "
                    f"Your current leave balance is "
                    f"{employee['leave_balance']} day(s). "
                    "Please contact HR for leave approval."
                )

            return "I could not find your employee record."

        return "Please check the employee dashboard for leave balances."

    # Department
    if "department" in text or "which team" in text:
        if (role or "").lower() == "employee":
            employee = get_employee_details(employee_id)

            if employee:
                return (
                    f"Your department is {employee['department']}."
                )

            return "I could not find your employee record."

        return "You can view employee departments in the admin dashboard."

    # Salary
    if any(word in text for word in ["salary", "pay", "earn"]):
        if (role or "").lower() == "employee":
            employee = get_employee_details(employee_id)

            if employee:
                return (
                    f"Your recorded salary is "
                    f"₹{float(employee['salary']):,.2f}. "
                    "For payroll questions, please contact HR."
                )

            return "I could not find your employee record."

        return "Admins can view salary information in employee records."

    # Employee name
    if "my name" in text or "who am i" in text:
        if (role or "").lower() == "employee":
            employee = get_employee_details(employee_id)

            if employee:
                return f"Your registered name is {employee['name']}."

            return "I could not find your employee record."

        return "You are logged in as an administrator."

    # Email
    if "email" in text:
        if (role or "").lower() == "employee":
            employee = get_employee_details(employee_id)

            if employee:
                return f"Your registered email is {employee['email']}."

            return "I could not find your employee record."

        return "You can view employee email addresses in the admin dashboard."

    # Leave policy
    if "policy" in text or "vacation" in text:
        return (
            "This is a demonstration HR system. "
            "For official leave policies and approvals, please contact HR."
        )

    # Default response
    return (
        "I'm your PeopleDesk HR Assistant. 🤖 "
        "You can ask about your department, salary, "
        "leave balance, name, email, attendance or holidays."
    )
