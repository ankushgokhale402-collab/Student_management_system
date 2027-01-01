import os
from contextlib import closing
import mysql.connector
from dotenv import load_dotenv

load_dotenv()
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', '3306')),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
}
DATABASE_NAME = os.getenv('DB_NAME', 'student_management_db')

def _server_connection():
    return mysql.connector.connect(**DB_CONFIG)

def get_connection():
    return mysql.connector.connect(**DB_CONFIG, database=DATABASE_NAME)

def init_db():
    with closing(_server_connection()) as conn:
        with closing(conn.cursor()) as cur:
            cur.execute(f"CREATE DATABASE IF NOT EXISTS `{DATABASE_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            conn.commit()
    with closing(get_connection()) as conn:
        with closing(conn.cursor()) as cur:
            cur.execute('''CREATE TABLE IF NOT EXISTS students (
                student_id INT AUTO_INCREMENT PRIMARY KEY,
                full_name VARCHAR(100) NOT NULL,
                age INT NOT NULL,
                gender VARCHAR(20),
                course VARCHAR(100) NOT NULL,
                email VARCHAR(120) UNIQUE NOT NULL,
                marks DECIMAL(5,2) NOT NULL,
                CONSTRAINT chk_age CHECK (age > 0),
                CONSTRAINT chk_marks CHECK (marks >= 0 AND marks <= 100)
            )''')
            conn.commit()

def add_student(name, age, gender, course, email, marks):
    with closing(get_connection()) as conn:
        with closing(conn.cursor()) as cur:
            cur.execute('INSERT INTO students (full_name,age,gender,course,email,marks) VALUES (%s,%s,%s,%s,%s,%s)', (name, age, gender, course, email, marks))
            conn.commit()
            return cur.lastrowid

def get_students():
    with closing(get_connection()) as conn:
        with closing(conn.cursor(dictionary=True)) as cur:
            cur.execute('SELECT student_id,full_name,age,gender,course,email,marks FROM students ORDER BY student_id')
            return cur.fetchall()

def get_student(student_id):
    with closing(get_connection()) as conn:
        with closing(conn.cursor(dictionary=True)) as cur:
            cur.execute('SELECT student_id,full_name,age,gender,course,email,marks FROM students WHERE student_id=%s', (student_id,))
            return cur.fetchone()

def update_student(student_id, name, age, gender, course, email, marks):
    with closing(get_connection()) as conn:
        with closing(conn.cursor()) as cur:
            cur.execute('UPDATE students SET full_name=%s,age=%s,gender=%s,course=%s,email=%s,marks=%s WHERE student_id=%s', (name, age, gender, course, email, marks, student_id))
            conn.commit()
            return cur.rowcount

def delete_student(student_id):
    with closing(get_connection()) as conn:
        with closing(conn.cursor()) as cur:
            cur.execute('DELETE FROM students WHERE student_id=%s', (student_id,))
            conn.commit()
            return cur.rowcount

def get_dashboard_stats():
    with closing(get_connection()) as conn:
        with closing(conn.cursor(dictionary=True)) as cur:
            cur.execute('''SELECT COUNT(*) total_students, AVG(marks) average_marks,
                MAX(marks) highest_marks, MIN(marks) lowest_marks,
                COUNT(DISTINCT course) total_courses FROM students''')
            return cur.fetchone()
