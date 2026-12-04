-- Source: ClassTrack database repository; kept locally for OOP startup/demo tooling.
-- Fictional demonstration data for the ClassTrack PostgreSQL database.
-- Safe to re-run: existing demo records are updated where applicable.

BEGIN;

INSERT INTO school_classes (class_name, academic_year)
VALUES
    ('JSS 1A', '2026/2027'),
    ('JSS 2A', '2026/2027'),
    ('JSS 3A', '2026/2027')
ON CONFLICT (class_name, academic_year) DO NOTHING;

UPDATE school_classes
SET class_name = 'JSS 1A'
WHERE class_name = 'DEMO JSS 1A' AND academic_year = '2026/2027';

UPDATE school_classes
SET class_name = 'JSS 2A'
WHERE class_name = 'DEMO JSS 2A' AND academic_year = '2026/2027';

INSERT INTO teachers (full_name, email, phone, password_hash)
VALUES
    ('Josephine Bangura', 'j.bangura@stjosephs-sl.edu.sl', '+232 76 410 215', ''),
    ('Samuel Koroma', 's.koroma@stjosephs-sl.edu.sl', '+232 78 522 890', ''),
    ('Kadiatu Sesay', 'k.sesay@stjosephs-sl.edu.sl', '+232 77 346 190', '')
ON CONFLICT (email) DO UPDATE SET
    full_name = EXCLUDED.full_name,
    phone = EXCLUDED.phone;

INSERT INTO class_teachers (class_id, teacher_id)
SELECT c.class_id, t.teacher_id
FROM school_classes AS c
JOIN teachers AS t ON (
    (c.class_name = 'JSS 1A' AND t.email = 'j.bangura@stjosephs-sl.edu.sl') OR
    (c.class_name = 'JSS 2A' AND t.email = 's.koroma@stjosephs-sl.edu.sl') OR
    (c.class_name = 'JSS 3A' AND t.email = 'k.sesay@stjosephs-sl.edu.sl')
)
WHERE c.academic_year = '2026/2027'
ON CONFLICT DO NOTHING;

WITH real_students (
    admission_number, full_name, class_name, guardian_name,
    guardian_phone, email, phone, address
) AS (
    VALUES
        ('DMO0001', 'Mohamed Kamara', 'JSS 1A', 'Alhaji Lamin Kamara', '+232 76 234 511', 'mohamed.kamara@student.stjosephs-sl.edu.sl', NULL, '14 Wilkinson Road, Freetown'),
        ('DMO0002', 'Aminata Koroma', 'JSS 1A', 'Mariatu Koroma', '+232 77 891 023', 'aminata.koroma@student.stjosephs-sl.edu.sl', NULL, '28 Hill Cot Road, Freetown'),
        ('DMO0003', 'Ibrahim Sesay', 'JSS 1A', 'Musa Sesay', '+232 88 302 441', 'ibrahim.sesay@student.stjosephs-sl.edu.sl', NULL, '7 Kissy Road, Freetown'),
        ('DMO0004', 'Fatmata Conteh', 'JSS 1A', 'Kadiatu Conteh', '+232 76 619 882', 'fatmata.conteh@student.stjosephs-sl.edu.sl', NULL, '42 Lumley Beach Road, Freetown'),
        ('DMO0005', 'Abubakar Bangura', 'JSS 1A', 'Sorie Bangura', '+232 79 114 705', 'abubakar.bangura@student.stjosephs-sl.edu.sl', NULL, '19 Circular Road, Freetown'),
        ('DMO0006', 'Mariama Turay', 'JSS 1A', 'Hassan Turay', '+232 76 905 334', 'mariama.turay@student.stjosephs-sl.edu.sl', NULL, '5 Brookfields, Freetown'),
        ('DMO0007', 'Sahr Mansaray', 'JSS 1A', 'Tambao Mansaray', '+232 78 441 920', 'sahr.mansaray@student.stjosephs-sl.edu.sl', NULL, '33 Spur Road, Freetown'),
        ('DMO0008', 'Zainab Jalloh', 'JSS 1A', 'Amadu Jalloh', '+232 77 550 198', 'zainab.jalloh@student.stjosephs-sl.edu.sl', NULL, '11 Pademba Road, Freetown'),
        ('DMO0009', 'Alusine Kargbo', 'JSS 2A', 'Brima Kargbo', '+232 76 772 610', 'alusine.kargbo@student.stjosephs-sl.edu.sl', '+232 76 772 611', '64 Waterloo Street, Freetown'),
        ('DMO0010', 'Isatu Fofanah', 'JSS 2A', 'Hawa Fofanah', '+232 88 912 304', 'isatu.fofanah@student.stjosephs-sl.edu.sl', NULL, '9 Aberdeen Ferry Road, Freetown'),
        ('DMO0011', 'Abdulai Tarawally', 'JSS 2A', 'Momodu Tarawally', '+232 79 603 812', 'abdulai.tarawally@student.stjosephs-sl.edu.sl', '+232 79 603 815', '21 Congo Cross, Freetown'),
        ('DMO0012', 'Hawa Sankoh', 'JSS 2A', 'Foday Sankoh', '+232 76 318 499', 'hawa.sankoh@student.stjosephs-sl.edu.sl', NULL, '16 Fourah Bay Road, Freetown'),
        ('DMO0013', 'Foday Kallon', 'JSS 2A', 'Bockarie Kallon', '+232 77 204 776', 'foday.kallon@student.stjosephs-sl.edu.sl', NULL, '39 Tengbeh Town, Freetown'),
        ('DMO0014', 'Adama Dumbuya', 'JSS 2A', 'Sallieu Dumbuya', '+232 78 839 102', 'adama.dumbuya@student.stjosephs-sl.edu.sl', NULL, '12 Goderich Street, Freetown'),
        ('DMO0015', 'Sulaiman Bah', 'JSS 2A', 'Mamadou Bah', '+232 76 540 287', 'sulaiman.bah@student.stjosephs-sl.edu.sl', '+232 76 540 288', '50 Siaka Stevens Street, Freetown'),
        ('DMO0016', 'Kadiatu Cole', 'JSS 2A', 'Emmanuel Cole', '+232 88 129 654', 'kadiatu.cole@student.stjosephs-sl.edu.sl', NULL, '3 Murray Town, Freetown'),
        ('DMO0017', 'Mabinty Sesay', 'JSS 3A', 'Sorie Sesay', '+232 76 442 218', 'mabinty.sesay@student.stjosephs-sl.edu.sl', NULL, '12 Regent Road, Freetown'),
        ('DMO0018', 'Lansana Kamara', 'JSS 3A', 'Isata Kamara', '+232 77 625 391', 'lansana.kamara@student.stjosephs-sl.edu.sl', NULL, '8 Congo Town, Freetown'),
        ('DMO0019', 'Yatta Bangura', 'JSS 3A', 'Mohamed Bangura', '+232 78 319 406', 'yatta.bangura@student.stjosephs-sl.edu.sl', NULL, '27 Wilkinson Road, Freetown'),
        ('DMO0020', 'Osman Turay', 'JSS 3A', 'Hawa Turay', '+232 88 514 027', 'osman.turay@student.stjosephs-sl.edu.sl', NULL, '16 Hill Station, Freetown')
)
INSERT INTO students (
    admission_number, full_name, class_id, guardian_name,
    guardian_phone, email, phone, address
)
SELECT
    d.admission_number, d.full_name, c.class_id,
    d.guardian_name, d.guardian_phone, d.email, d.phone, d.address
FROM real_students AS d
JOIN school_classes AS c
  ON c.class_name = d.class_name
 AND c.academic_year = '2026/2027'
ON CONFLICT (admission_number) DO UPDATE SET
    full_name = EXCLUDED.full_name,
    class_id = EXCLUDED.class_id,
    guardian_name = EXCLUDED.guardian_name,
    guardian_phone = EXCLUDED.guardian_phone,
    email = EXCLUDED.email,
    phone = EXCLUDED.phone,
    address = EXCLUDED.address;

INSERT INTO attendance_sessions (
    class_id, teacher_id, attendance_date, period_name, session_status
)
SELECT c.class_id, ct.teacher_id,
       CURRENT_DATE - day.days_ago, period.period_name, 'Submitted'
FROM school_classes AS c
CROSS JOIN (VALUES (0), (1), (2), (3), (4), (5), (6)) AS day(days_ago)
CROSS JOIN (VALUES ('Morning'), ('Afternoon')) AS period(period_name)
LEFT JOIN class_teachers AS ct ON ct.class_id = c.class_id
WHERE c.class_name IN ('JSS 1A', 'JSS 2A', 'JSS 3A')
  AND c.academic_year = '2026/2027'
ON CONFLICT (class_id, attendance_date, period_name) DO NOTHING;

WITH ranked_records AS (
    SELECT a.session_id, a.attendance_date, a.period_name,
           s.student_id,
           row_number() OVER (PARTITION BY a.session_id ORDER BY s.admission_number) AS position
    FROM attendance_sessions AS a
    JOIN school_classes AS c USING (class_id)
    JOIN students AS s ON s.class_id = c.class_id AND s.is_active
    WHERE c.class_name IN ('JSS 1A', 'JSS 2A', 'JSS 3A')
      AND c.academic_year = '2026/2027'
      AND a.attendance_date BETWEEN CURRENT_DATE - 6 AND CURRENT_DATE
      AND a.period_name = 'Morning'
)
INSERT INTO attendance_records (session_id, student_id, attendance_status)
SELECT session_id, student_id,
       CASE (position + EXTRACT(DAY FROM attendance_date)::INTEGER +
             CASE WHEN period_name = 'Afternoon' THEN 2 ELSE 0 END) % 9
           WHEN 0 THEN 'Absent'
           WHEN 1 THEN 'Late'
           WHEN 2 THEN 'Excused'
           WHEN 3 THEN 'Absent'
           ELSE 'Present'
       END
FROM ranked_records
ON CONFLICT (session_id, student_id) DO NOTHING;

COMMIT;
