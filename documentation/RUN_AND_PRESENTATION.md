# ClassTrack OOP: Run and Demonstration Guide

## Purpose

This repository contains the Python/PyQt6 ClassTrack application. It uses a shared PostgreSQL database named `classtrack`, while database schema and advanced SQL artifacts are maintained in the separate database repository.

## Requirements

- Python 3.10 or later
- PostgreSQL 14 or later
- A local or network PostgreSQL server
- Dependencies in `requirements.txt`

## Install

From the OOP project root:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` locally:

```text
DB_HOST=localhost
DB_PORT=5432
DB_NAME=classtrack
DB_USER=postgres
DB_PASSWORD=your_local_password
```

Do not commit `.env`. The password must remain local. Confirm that the database repository and OOP repository use the same `DB_HOST`, `DB_PORT`, `DB_NAME`, and `DB_USER`.

## Run

From the project root:

```powershell
py frontend\main.py
```

From the frontend directory:

```powershell
cd frontend
py main.py
```

The application imports correctly from both locations. If the GUI is started from `frontend/`, the entry point adds the project root to Python's import path.

On first launch, create the administrator account. On later launches, sign in with an administrator or assigned teacher account.

## Optional demo data

From the project root:

```powershell
py frontend\seed_demo.py
```

Do not use this in a real school database. Demo classes, students, and attendance use fictional `DEMO`/`DMO` identifiers.

## Presentation workflow

1. Open PostgreSQL/pgAdmin and confirm `classtrack` is selected.
2. Start the PyQt6 application.
3. Create or sign in to an account.
4. Open Classes and assign a teacher.
5. Open Students and add a fictional student.
6. Open Attendance, choose the class/date/period, mark the student, and save.
7. Return to pgAdmin and run:

```sql
SELECT s.admission_number, s.full_name, c.class_name,
       r.attendance_status, r.marked_at
FROM attendance_records AS r
JOIN students AS s USING (student_id)
JOIN attendance_sessions AS a USING (session_id)
JOIN school_classes AS c USING (class_id)
ORDER BY r.marked_at DESC;
```

This demonstrates that the application and pgAdmin use the same database, not two copies.

## Explain the application layers

- `frontend/views/`: PyQt6 pages, forms, tables, and user actions
- `frontend/controllers/`: application workflows and validation coordination
- `frontend/services/`: authentication and report helpers
- `frontend/models/`: domain objects and OOP validation
- `database/`: PostgreSQL schema and demo seed SQL
- `database.py` is a package module under `database/__init__.py`: PostgreSQL connection, transaction, query, and schema initialization support

## Explain the database interaction

- psycopg2 sends parameterized SQL to PostgreSQL.
- `%s` placeholders keep form values outside SQL text.
- One database connection/transaction context commits successful writes and rolls back errors.
- Passwords are stored as PBKDF2-HMAC-SHA256 hashes, not plaintext.
- Attendance saving updates or inserts session and mark rows in a transaction.
- pgAdmin reads the same shared tables used by the application.

## Troubleshooting

- **Module not found:** run `py frontend\main.py` from the project root, or activate the project's Python environment and run `py main.py` from `frontend/`.
- **Database connection refused:** start PostgreSQL and confirm `.env` host/port.
- **Database does not exist:** connect to the existing shared `classtrack` database. Do not create a second database for this app.
- **Password authentication failed:** confirm `DB_USER` and `DB_PASSWORD` in the local `.env`.
- **Missing tables:** apply the database repository scripts to `classtrack` through pgAdmin before the demonstration.
- **PyQt6 or dependency error:** activate the project environment and run `python -m pip install -r requirements.txt`.

## Two-repository boundaries

Do not place database schema design scripts into the PyQt application repository as the source of truth. Do not copy the application into the database repository.

When database structure changes:

1. Update and test SQL in the database repository.
2. Execute it in the shared `classtrack` database.
3. Verify existing Python queries and models still work.
4. Update this OOP documentation if an application workflow changes.
