# ClassTrack

ClassTrack is a Python desktop application for managing school classes, student and teacher records, attendance registers, and attendance reports. It was created as a PROG211 OOP course project and is built with PyQt6 and PostgreSQL..

This README is intended as a high-level map of the project: it describes what the application does, how its layers fit together, where important behavior lives, and how to run it. For detailed instructions, see the linked project documentation below.

## What the application does

- **Authentication and roles:** On the first run, create the initial administrator account. Administrators can create teacher accounts. An administrator can manage school data; a teacher can view the overview and record attendance only for assigned classes.
- **Classes:** Create and deactivate classes for an academic year, and assign teachers to classes.
- **Students:** Add, search, edit, and deactivate student records; associate students with a class. Guardian and contact fields are optional.
- **Teachers:** Add, search, edit, and deactivate teacher accounts; view their class assignments.
- **Attendance:** Load a class register for a date and period, mark students Present, Absent, Late, or Excused, and submit or correct the register. Keyboard shortcuts P, A, L, and E are available in the register.
- **Overview and charts:** Review attendance information in the dashboard.
- **Reports:** View student attendance history or teacher session summaries, filter by dates and available report filters, and export results as CSV.

Excused marks are stored as `Excused` in the database, and are excluded from the attendance-rate denominator. A register is unique for each class, date, and period. The application uses fictional demonstration records only when the optional seed script is run.

## Technology

- Python 3.10 or later
- PyQt6 desktop GUI
- PostgreSQL 14 or later
- psycopg2 for PostgreSQL access
- python-dotenv for local environment configuration
- ReportLab and pypdf (optional; only for building the printable manual)

The project is currently documented for Windows. Python, Qt, and PostgreSQL are available on other platforms, but this repository does not claim that cross-platform setup has been tested.

## Run locally

### 1. Prepare PostgreSQL

Install and start PostgreSQL, then create the database configured below. For the default configuration, create a database named `classtrack`:

```sql
CREATE DATABASE classtrack;
```

### 2. Create a Python environment and install dependencies

From the repository root in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 3. Configure the database

Copy `.env.example` to `.env` and set values for your local PostgreSQL server. Keep `.env` private and do not commit real credentials.

```powershell
Copy-Item .env.example .env
```

Configuration variables:

| Variable | Default | Purpose |
| --- | --- | --- |
| `DB_HOST` | `localhost` | PostgreSQL server host |
| `DB_PORT` | `5432` | PostgreSQL server port |
| `DB_NAME` | `classtrack` | Database name |
| `DB_USER` | `postgres` | Database account |
| `DB_PASSWORD` | empty | Database account password |

### 4. Launch the application

Run from the repository root using the same Python environment where dependencies were installed:

```powershell
python frontend\main.py
```

At startup, ClassTrack applies `database/schema.sql` using an idempotent schema initialization routine. If the database has no administrator account, the first-run screen prompts you to create one; no default password is provided. If startup reports a database connection error, confirm PostgreSQL is running and the `.env` settings are correct.

## Optional demo data

To load the repeatable, fictional demonstration dataset into the configured database:

```powershell
python frontend\seed_demo.py
```

This adds three classes, three teacher records, 20 students, and seven days of attendance sessions (morning and afternoon). It does not create user accounts or passwords; sign in using an administrator account created in the application. Do not load demo data into a production school database.

## How the code is organized

```text
frontend/
  main.py                    Application entry point, app shell, navigation, startup
  controllers/               Coordinates data operations and application workflows
    attendance_controller.py Attendance access checks, roster loading, transactional save
    student_controller.py    Student search, validation, record changes
    teacher_controller.py    Teacher query and model mapping
  models/                    Domain objects and business rules
    person.py                Abstract shared Person contract
    student.py               Student type, identity and admission-number validation
    teacher.py               Teacher type and identity
    school_class.py          Class aggregate with encapsulated student collection
    attendance.py            Status enum, roster and attendance session
    results.py               Attendance summary and attendance-rate calculation
  services/                  Cross-page services
    auth.py                  Sign-in/setup dialogs and password hashing
    report_services.py       Queries for student and teacher reports
  views/                     PyQt6 pages and reusable UI components
    dashboard.py             Overview
    attendance.py            Attendance register
    students.py              Student management
    classes.py               Class management and teacher assignment
    teachers.py              Teacher management
    reports.py               Attendance reports and CSV export
    charts.py                Dashboard charts
    common.py                Shared view helpers
database/
  __init__.py                 PostgreSQL connection and schema bootstrap
  schema.sql                  Tables, constraints, indexes, additive updates
  seed_demo.sql               Fictional demonstration records
  new_data.sql                Legacy note directing to the supported demo seed
assets/icons/                 Sidebar icons for application pages
documentation/
  ARCHITECTURE.md             Architecture and OOP evidence
  DPG_ALIGNMENT.md            Digital Public Goods discussion and open safeguards
  RUN_AND_PRESENTATION.md     Setup and demonstration walkthrough
  USER_MANUAL.md              User-facing workflow and safety guide
  build_manual.py             Converts the manual source into a PDF
output/pdf/
  ClassTrack_User_Manual.pdf  Generated printable manual
requirements.txt              Runtime Python dependencies
requirements-docs.txt         Optional PDF generation dependencies
.env.example                  Template for local database configuration
```

## Architecture and data flow

<<<<<<< HEAD
The application separates the GUI, workflows, domain rules, and persistence:

1. A page in `frontend/views/` collects input and displays results.
2. Its controller or service in `frontend/controllers/` or `frontend/services/` validates and coordinates the operation.
3. Domain objects in `frontend/models/` represent and validate school concepts.
4. The `Database` gateway in `database/__init__.py` opens a PostgreSQL connection for each operation and returns query rows as dictionaries.

For example, the attendance page asks `AttendanceController` for a permitted class and its roster. The controller builds an `AttendanceSession` containing an `AttendanceRoster`. When the register is saved, the controller rechecks class authorization and the active roster, then writes the session and marks in one transaction. If a database operation fails, the transaction is rolled back.

SQL statements use psycopg2 parameters for user-supplied values. The database schema reinforces application rules with foreign keys, unique constraints, status checks, and indexes.

## Database model

`database/schema.sql` defines these main tables:

- `school_classes`: class name, academic year, and active state; class name plus academic year is unique.
- `teachers`: teacher identity, contact information, password hash, and active state.
- `administrators`: administrator identity, password hash, and active state.
- `class_teachers`: many-to-many teacher/class assignment.
- `students`: admission number, name, class, optional contact/guardian information, and active state.
- `attendance_sessions`: class, teacher, attendance date, period, and submission state; class/date/period is unique.
- `attendance_records`: one student's status in a session; session/student is unique and status is constrained to Present, Absent, Late, or Excused.

Deactivating people or classes retains their historical records rather than deleting them. Attendance records cascade when their session is deleted; referential rules for other relationships are defined in the schema.

## Object-oriented programming and data structures

The project demonstrates the OOP topics in the course assessment:

- **Classes and objects:** Domain types model people, students, teachers, school classes, attendance sessions, rosters, statuses, and summaries.
- **Inheritance:** `Student` and `Teacher` derive from the abstract `Person` class.
- **Polymorphism:** Both person subtypes implement `role` and `display_identity()` with type-specific behavior.
- **Encapsulation:** Validated properties protect person names and student admission numbers. `SchoolClass` manages a private student list and exposes a tuple snapshot. `AttendanceRoster` encapsulates its student and status dictionaries and provides methods to mark and summarize attendance.
- **Data structures:** Dictionaries keyed by student ID support roster lookups and marks; lists carry query results; tuples and frozensets provide snapshots and roster comparisons; `Counter` aggregates statuses; an enum constrains attendance statuses; and a frozen dataclass represents summary data.

See [Architecture and OOP evidence](documentation/ARCHITECTURE.md) for a class diagram and further explanation.

## Assessment criteria shown in the supplied image

The image lists the following criteria and marks:

| Criterion | Marks |
| --- | ---: |
| Classes and objects | 15 |
| Data Structures | 10 |
| Encapsulation, Inheritance & Polymorphism | 15 |
| GUI Development (PyQt6) | 15 |
| Database Integration (PostgreSQL) | 10 |
| Digital Public Goods Standards | 5 |
| Documentation (Hardcopy) & GitHub Submission | 5 |

The image also states that the assignment carries 100 marks and contributes 25% to the module total. The criteria visible in the image sum to 75 marks; this README preserves the visible values without inferring criteria not shown.

## Security, privacy, and project limitations

- Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes, not plaintext. The account setup flow requires at least eight characters for the initial administrator password.
- Teacher attendance access is limited to classes assigned to that teacher, and the controller checks authorization during load and save.
- Student details and attendance data are sensitive. Protect database credentials, backups, and exported CSV files; use fictional records for demos.
- This is a course prototype, not a certified or registered Digital Public Good and not a statement of legal compliance. Before any real-school deployment, establish the applicable privacy, retention, access, backup, and incident-response procedures.
- The project documentation describes work split across application and database repositories in its presentation guide; the SQL scripts in this repository are the local schema/bootstrap and demo-seed inputs used by this application.

See [DPG alignment notes](documentation/DPG_ALIGNMENT.md) for the project's evidence and remaining safeguards.

## Documentation and printable manual

- [User manual](documentation/USER_MANUAL.md): administrator and teacher workflows, safe use, and troubleshooting.
- [Run and presentation guide](documentation/RUN_AND_PRESENTATION.md): setup and a demonstration sequence.
- [Architecture notes](documentation/ARCHITECTURE.md): layers, domain objects, OOP and data structures.
- [DPG alignment notes](documentation/DPG_ALIGNMENT.md): discussion of Digital Public Goods considerations and gaps.

To regenerate the printable manual, install the optional documentation dependencies and run the builder:

```powershell
python -m pip install -r requirements-docs.txt
python documentation\build_manual.py
```

The generated PDF is written to `output/pdf/ClassTrack_User_Manual.pdf`.

## Licensing

The repository includes `LICENSE`, `LICENCE.md`, and `COPYRIGHT.md`; consult these files for the project's licensing and attribution details. Third-party dependencies retain their own licenses.
=======
See [the architecture notes](ARCHITECTURE.md) for the classes, inheritance, encapsulation, polymorphism, and data structures used in the application. [The DPG alignment notes](DPG_ALIGNMENT.md) document the project's current evidence and remaining safeguards. The [user manual](USER_MANUAL.md) is formatted for printing. Use [Run and Presentation Guide](RUN_AND_PRESENTATION.md) for setup and live demonstration steps. ClassTrack is not certified or listed as a Digital Public Good.

# Group Members
>>>>>>> 0ebc1f05941d0a3bc8ec0e3b3f91187d6653a246
