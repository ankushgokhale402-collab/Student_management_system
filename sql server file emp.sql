CREATE DATABASE IF NOT EXISTS student_management_db;
CREATE USER IF NOT EXISTS 'student_app'@'localhost' IDENTIFIED BY 'Student@12345';
ALTER USER 'student_app'@'localhost' IDENTIFIED BY 'Student@12345';
GRANT ALL PRIVILEGES ON student_management_db.* TO 'student_app'@'localhost';


SHOW TABLES;

SELECT * FROM student_management_db.students;