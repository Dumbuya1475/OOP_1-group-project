-- ClassTrack PostgreSQL schema
-- This file contains structure only. Demo records belong in a separate seed script.

CREATE TABLE IF NOT EXISTS school_classes (
    class_id SERIAL PRIMARY KEY,
    class_name VARCHAR(60) NOT NULL,
    academic_year VARCHAR(20) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    UNIQUE (class_name, academic_year)
);

CREATE TABLE IF NOT EXISTS teachers (
    teacher_id SERIAL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    phone VARCHAR(40),
    password_hash TEXT NOT NULL DEFAULT '',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS administrators (
    administrator_id SERIAL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS class_teachers (
    class_id INTEGER NOT NULL REFERENCES school_classes(class_id) ON DELETE CASCADE,
    teacher_id INTEGER NOT NULL REFERENCES teachers(teacher_id) ON DELETE CASCADE,
    PRIMARY KEY (class_id, teacher_id)
);

CREATE TABLE IF NOT EXISTS students (
    student_id SERIAL PRIMARY KEY,
    admission_number VARCHAR(40) NOT NULL UNIQUE,
    full_name VARCHAR(120) NOT NULL,
    class_id INTEGER NOT NULL REFERENCES school_classes(class_id),
    guardian_name VARCHAR(120),
    guardian_phone VARCHAR(40),
    email VARCHAR(150),
    phone VARCHAR(40),
    address VARCHAR(240),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS attendance_sessions (
    session_id SERIAL PRIMARY KEY,
    class_id INTEGER NOT NULL REFERENCES school_classes(class_id),
    teacher_id INTEGER REFERENCES teachers(teacher_id) ON DELETE SET NULL,
    attendance_date DATE NOT NULL DEFAULT CURRENT_DATE,
    period_name VARCHAR(50) NOT NULL DEFAULT 'Morning',
    session_status VARCHAR(12) NOT NULL DEFAULT 'Draft'
        CHECK (session_status IN ('Draft', 'Submitted')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (class_id, attendance_date, period_name)
);

CREATE TABLE IF NOT EXISTS attendance_records (
    record_id SERIAL PRIMARY KEY,
    session_id INTEGER NOT NULL REFERENCES attendance_sessions(session_id) ON DELETE CASCADE,
    student_id INTEGER NOT NULL REFERENCES students(student_id),
    attendance_status VARCHAR(10) NOT NULL
        CHECK (attendance_status IN ('Present', 'Absent', 'Late', 'Excused')),
    marked_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (session_id, student_id)
);

-- Additive updates for databases created from the earlier course scaffold.
ALTER TABLE school_classes ADD COLUMN IF NOT EXISTS is_active BOOLEAN NOT NULL DEFAULT TRUE;
ALTER TABLE teachers ADD COLUMN IF NOT EXISTS phone VARCHAR(40);
ALTER TABLE teachers ADD COLUMN IF NOT EXISTS password_hash TEXT NOT NULL DEFAULT '';
ALTER TABLE teachers ADD COLUMN IF NOT EXISTS is_active BOOLEAN NOT NULL DEFAULT TRUE;
ALTER TABLE teachers ADD COLUMN IF NOT EXISTS created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP;
ALTER TABLE students ADD COLUMN IF NOT EXISTS guardian_name VARCHAR(120);
ALTER TABLE students ADD COLUMN IF NOT EXISTS guardian_phone VARCHAR(40);
ALTER TABLE students ADD COLUMN IF NOT EXISTS email VARCHAR(150);
ALTER TABLE students ADD COLUMN IF NOT EXISTS phone VARCHAR(40);
ALTER TABLE students ADD COLUMN IF NOT EXISTS address VARCHAR(240);
ALTER TABLE students ADD COLUMN IF NOT EXISTS created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP;
ALTER TABLE attendance_sessions ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP;
ALTER TABLE attendance_records ADD COLUMN IF NOT EXISTS marked_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP;

CREATE INDEX IF NOT EXISTS idx_students_class_active ON students(class_id, is_active);
CREATE INDEX IF NOT EXISTS idx_sessions_date_class ON attendance_sessions(attendance_date, class_id);
CREATE INDEX IF NOT EXISTS idx_records_student ON attendance_records(student_id);
