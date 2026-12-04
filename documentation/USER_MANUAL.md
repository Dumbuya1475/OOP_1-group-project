# ClassTrack user manual

**School Attendance Management System**  
Python + PyQt6 + PostgreSQL  
Course project: PROG211

## Purpose

ClassTrack replaces paper class registers with a desktop workflow for maintaining a student register, recording daily attendance, and reviewing attendance history. It is intended for school administrators and teachers.

## Installation and first launch

1. Install Python 3.10 or later and PostgreSQL 14 or later.
2. Create the PostgreSQL database, for example `classtrack`.
3. Create a Python virtual environment and install dependencies with `python -m pip install -r requirements.txt`.
4. Copy `.env.example` to `.env`. Set `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD`. Keep `.env` private.
5. Run `python frontend/main.py`. ClassTrack applies `database/schema.sql` and asks you to create the first administrator account.

## Administrator workflow

1. Sign in with the administrator account created on first launch.
2. Open **Classes** and add a class and academic year. You can assign a teacher during setup or select a class and choose **Assign teacher** later.
3. Open **Teachers** to register a teacher. Set a temporary password and provide the teacher's sign-in email.
4. Open **Students** to add students, assign them to classes, and optionally record student email, phone, home address, guardian name, and guardian phone. Edit or deactivate records from the row actions. These fields are optional so schools can collect only information they need.
5. Open **Attendance**, select a class, date, and period, then load the register. Mark students with the colored buttons or the P (Present), A (Absent), L (Late), and E (Exempted) keys while a student row is selected. Save the register when finished.
6. Open **Reports** and choose **Student attendance** for one student's dated mark history, or **Teacher sessions** for registers recorded by one teacher. Set the date range; student reports can also filter by class and status. Export either report to CSV. Color-coded status and rate cells make patterns easier to scan.

## Teacher workflow

1. Sign in with the email and password issued by the administrator.
2. Open **Attendance**. Only classes assigned to the signed-in teacher appear.
3. Load the class/date/period register, mark each student, and save.

Submitted registers can be reopened by an authorized account to correct and resave statuses. The application keeps one register per class, date, and period. Exempted marks are stored as `Excused` in PostgreSQL for backward compatibility and are excluded from the attendance-rate denominator.

## Optional fictional demo records

With `.env` configured and dependencies installed, run `python frontend/seed_demo.py` using the project's Python environment. It inserts three classes, three teachers, 20 fictional students, and seven days of morning and afternoon attendance. It creates no users or passwords. Do not load the demo dataset into a production database.

## Sensitive data and safe use

Student names, email addresses, phone numbers, home addresses, guardian contacts, and attendance history are sensitive school records. Enter real records only when the school authorizes it and protects the database and exports. Use fictional students in demonstrations. The prototype is not a substitute for the school's approved privacy, retention, safeguarding, or incident-response procedures.

## Troubleshooting

- **PostgreSQL password error:** check `DB_USER` and `DB_PASSWORD` in the root `.env` file.
- **Database not found:** create the database named by `DB_NAME` before launching.
- **Missing `psycopg2`:** use the project interpreter to run `python -m pip install -r requirements.txt`.
- **PyQt6 blocked by Windows Smart App Control:** this is a Windows policy issue affecting the native PyQt component, not a ClassTrack database setting. Follow the school's device policy or use an authorized development environment.
