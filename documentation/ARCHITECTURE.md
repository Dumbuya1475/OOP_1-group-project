# ClassTrack architecture and OOP evidence

## Layers

- **Views** (`views/`) render PyQt6 widgets, collect user input, and show results.
- **Controllers** (`controllers/`) coordinate user actions, authorization, and persistence.
- **Models** (`models/`) validate and represent school people, classes, attendance, and summaries.
- **Database gateway** (`database.py`) owns PostgreSQL connections and transactions.

The attendance screen is the clearest end-to-end example: `AttendancePage` asks `AttendanceController` for assigned classes and a roster, changes the `AttendanceRoster`, and asks the controller to save the `AttendanceSession`. The controller enforces teacher-to-class assignment and writes the whole register in a transaction.

## Classes, inheritance, encapsulation, and polymorphism

`Person` is an abstract base class. `Student` and `Teacher` inherit its validated name and email properties, and each overrides `role` and `display_identity()`. The student and teacher views call the same `display_identity()` operation on their model objects; each subtype supplies its own formatted identity.

Encapsulation is demonstrated by validated `Person.full_name` and `Student.admission_number` properties, `SchoolClass`'s private student list, and `AttendanceRoster`'s private student/status dictionaries. Callers receive tuple/frozen-set snapshots or a copy of marks and make updates through methods such as `add_student()` and `mark()`.

## Data structures

- `list[Student]` carries search results from controllers to views.
- `SchoolClass` holds students in a private list and exposes a tuple snapshot.
- `AttendanceRoster` uses a dictionary keyed by student ID for constant-time status lookup and update.
- `frozenset` compares the loaded roster with the active database roster before saving.
- `Counter` produces present/absent/late/excused totals.
- Dictionaries carry validated form values and parameterized SQL result rows.

## Class diagram

```mermaid
classDiagram
    Person <|-- Student
    Person <|-- Teacher
    SchoolClass o-- Student
    AttendanceSession *-- AttendanceRoster
    AttendanceRoster o-- Student
    AttendanceRoster ..> AttendanceStatus
    AttendanceRoster ..> AttendanceSummary
    AttendancePage --> AttendanceController
    AttendanceController --> Database
    StudentsPage --> StudentController
    StudentController --> Database
```

## Database model

`school_classes` groups students by academic year. `class_teachers` assigns teachers to classes. `attendance_sessions` identifies a class, date, and period; `attendance_records` stores one student's status per session. Unique constraints prevent duplicate registers and duplicate student marks. Deactivation retains historical attendance.
