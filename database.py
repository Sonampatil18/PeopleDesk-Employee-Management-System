
import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME", "employee_db")
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(150) NOT NULL UNIQUE,
            department VARCHAR(100) NOT NULL,
            salary DECIMAL(10,2) NOT NULL,
            leave_balance INT NOT NULL DEFAULT 20,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(80) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            role ENUM('admin','employee') NOT NULL DEFAULT 'employee',
            employee_id INT NULL UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            CONSTRAINT fk_user_employee FOREIGN KEY (employee_id)
                REFERENCES employees(id) ON DELETE SET NULL
        )
    """)

    conn.commit()
    cur.close()
    conn.close()
    create_default_admin()


def create_default_admin():
    from werkzeug.security import generate_password_hash

    admin_password = os.getenv("ADMIN_PASSWORD")

    if not admin_password:
        raise ValueError("ADMIN_PASSWORD is missing from the .env file.")

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id FROM users WHERE username=%s", ("admin",))
    exists = cur.fetchone()

    if not exists:
        cur.execute(
            "INSERT INTO users (username,password_hash,role) VALUES (%s,%s,'admin')",
            ("admin", generate_password_hash(admin_password))
        )
        conn.commit()

    cur.close()
    conn.close()
