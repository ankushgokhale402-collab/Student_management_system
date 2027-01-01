# Student_management_system

# 🎓 Student Management System

A local student-record management web application built with Python, Streamlit and MySQL.

## Features
- Dashboard: total students, average/highest/lowest marks and course count.
- Add, view, search, update and delete student records.
- Search by student ID, name or email; filter by course; sort by marks.
- CSV export, Pass/Fail status (40+ = Pass), course distribution and marks charts.
- MySQL database/table auto-creation and parameterized SQL queries.

## Project files
```text
student_management_system/
├── app.py
├── database.py
├── requirements.txt
├── .env.example
├── .env          # create locally; never commit
├── .gitignore
└── README.md
```

## Run on Windows / VS Code
1. Install Python 3 and MySQL Server, then start the MySQL service.
2. Open this folder in VS Code and its terminal.
3. Create and activate a virtual environment:
   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```
4. Install packages:
   ```powershell
   python -m pip install -r requirements.txt
   ```
5. Copy `.env.example` to `.env` and set your MySQL credentials:
   ```env
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=your_mysql_password
   DB_NAME=student_management_db
   ```
6. Run:
   ```powershell
   streamlit run app.py
   ```
7. Open http://localhost:8501 in your browser.

The configured MySQL account needs permission to create a database and tables. On first run, the app creates `student_management_db` and its `students` table automatically. Do not upload `.env` or real database credentials to GitHub.

## Database columns
`student_id` (auto-increment primary key), `full_name`, `age`, `gender`, `course`, `email` (unique), `marks` (0–100).

## Troubleshooting
- Connection error: check MySQL is running and `.env` host, port, username and password.
- Access denied: verify credentials and database-creation privileges.
- Missing module: activate `.venv` and rerun `python -m pip install -r requirements.txt`.
- Port in use: `streamlit run app.py --server.port 8502`.

## Author
Ankush Gokhale
