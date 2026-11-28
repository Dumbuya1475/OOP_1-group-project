# ClassTrack - School Attendance Management System

ClassTrack is a Windows desktop application built with Python, PyQt6 and PostgreSQL. It provides secure administrator and teacher sign-in, school class setup, student and teacher records, class attendance registers, an overview dashboard, and CSV attendance reports.

Attendance can be marked quickly with P/A/L/E buttons or keyboard shortcuts. Status colors and attendance-rate colors are shared across the register, dashboard, and reports.

## Requirements

- Windows 11
- Python 3.10 or later
- PostgreSQL 14 or later, running locally or on a school network

## Setup

1. Create a PostgreSQL database named `classtrack` (or choose another name in `.env`). For example, in `psql` run `CREATE DATABASE classtrack;`.
2. Create and activate a virtual environment in the project folder:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install the dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env` and set the database credentials. Do not commit `.env`.
5. Start ClassTrack with the same virtual environment used to install requirements:

   ```powershell
   python main.py
   ```

   In Bash using Windows Python interop, the existing `venv` can be used with `./venv/Scripts/python.exe main.py`.

On first launch, ClassTrack creates the application tables and asks you to create the first administrator. No default administrator password is included. Administrators can then add classes, assign a teacher, register teachers and students, and mark attendance. Teacher accounts sign in with the email and password set by the administrator and can mark registers for assigned classes.

## Optional demo data

To populate the dashboard and reports with fictional records, run the seed script after setting up `.env` and installing requirements. Use the same project Python environment as the app:

```powershell
.\venv\Scripts\python.exe seed_demo.py
```

From Bash with Windows Python interop, use:

```bash
./venv/Scripts/python.exe seed_demo.py
```

The script adds two classes, 16 clearly labeled fictional students, and recent attendance. It is safe to run more than once on the same day and creates no accounts or passwords. Demo names and contact details are not real. Do not load demo data into a production school database.

## Printable manual

The manual source is `docs/USER_MANUAL.md`. To regenerate its print-ready PDF, install the optional document dependencies and run the builder:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements-docs.txt
.\venv\Scripts\python.exe docs\build_manual.py
```

The generated file is `output/pdf/ClassTrack_User_Manual.pdf`.

## Attendance and reports

Attendance is recorded by class, date and period. Reopening a register lets an authorized user correct and resubmit its statuses. Each student can be marked Present, Absent, Late or Excused. Student records can include email, phone, address and guardian contact details. Reports can show one student's attendance history or the sessions recorded by one teacher, and export the selected report as UTF-8 CSV.

## Project layout

```text
main.py                 PyQt6 application and navigation
database.py             PostgreSQL connection and schema initialization
database/schema.sql     Tables, indexes and additive schema updates
database/seed_demo.sql  Optional fictional classes, students and attendance
seed_demo.py            Run the optional demo data seed
models/                 Validated school-person and attendance domain objects
controllers/            Student and attendance application workflows
services/               Password hashing and account sign-in
views/                  Dashboard, attendance, management and report screens
docs/                   Architecture, DPG alignment, and printable user manual
requirements-docs.txt   Optional manual PDF generation dependencies
LICENSE                 GPL-3.0-only license text
```

The UI talks to PostgreSQL through parameterized queries. Passwords are stored as PBKDF2-HMAC-SHA256 hashes; plaintext passwords are not stored. Set `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD` in `.env` to configure the connection.

See [the architecture notes](ARCHITECTURE.md) for the classes, inheritance, encapsulation, polymorphism, and data structures used in the application. [The DPG alignment notes](DPG_ALIGNMENT.md) document the project's current evidence and remaining safeguards. The [user manual](USER_MANUAL.md) is formatted for printing. Use [Run and Presentation Guide](RUN_AND_PRESENTATION.md) for setup and live demonstration steps. ClassTrack is not certified or listed as a Digital Public Good.

# Group Members
