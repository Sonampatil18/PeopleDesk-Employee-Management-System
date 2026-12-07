# PeopleDesk – Employee Management System with HR Chatbot

PeopleDesk is a web-based Employee Management System developed using Python Flask and MySQL. It helps administrators manage employee records and allows employees to view their personal information through a simple dashboard. It also includes an HR chatbot for answering common employee queries.

## Features

- User login and authentication
- Role-based access for Admin and Employee
- Employee record management (Add, View, Edit, Delete)
- Employee dashboard
- HR chatbot for common employee queries
- Employee leave balance information
- Secure password hashing
- MySQL database integration

## Technologies Used

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python, Flask
- **Database:** MySQL
- **Libraries:** Flask, MySQL Connector, Python-dotenv, Werkzeug

## Project Structure

```text
PeopleDesk/
│
├── app.py
├── database.py
├── chatbot.py
├── schema.sql
├── requirements.txt
├── .gitignore
│
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── employee_form.html
│   └── login.html
│
└── static/
    ├── chat.js
    └── style.css
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Sonampatil18/PeopleDesk-Employee-Management-System.git
```

### 2. Open the project folder

```bash
cd PeopleDesk-Employee-Management-System
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure MySQL

- Open MySQL Workbench.
- Create the database using `schema.sql`.
- Make sure your MySQL server is running.

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=employee_db
ADMIN_PASSWORD=your_admin_password
FLASK_SECRET_KEY=your_long_random_secret
```

Replace the example values with your own credentials.

### 6. Run the application

```bash
python app.py
```

### 7. Open in browser

```text
http://127.0.0.1:5000/
```

## Security

- Passwords are stored using password hashing.
- Database credentials are stored in environment variables.
- The `.env` file is excluded from Git using `.gitignore`.
- Admin routes are protected using role-based access control.

## Future Improvements

- Employee attendance tracking
- Leave request and approval system
- HR chatbot enhancements
- Employee report generation

## Author

**Sonam Patil**

GitHub: https://github.com/Sonampatil18

---

*Developed as an academic software development project.*
