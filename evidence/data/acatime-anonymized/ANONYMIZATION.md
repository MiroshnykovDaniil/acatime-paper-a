# Anonymization of the AcaTime faculty instances

Files `inst1-2025-2026-sem1-anonymized.json` and `inst2-s3-2024-2025-sem2-anonymized.json`
are derived from the production season DTOs by `anonymize_acatime.py`:

- `teacher.name` → `"T<teacherId>"`, `teacher.position` → `"Faculty staff"`
- `group.name` → `"G<groupId>"`, subgroup display names → `null`
- `classroom.name` → `"R<classroomId>"`
- subjects/disciplines, course years, educational programs, classroom types, student counts,
  weekly lesson counts and the full `userFunctions` rule set are kept unchanged.

Because every estimation rule and hard constraint keys on numeric IDs, the anonymized
instances produce **bit-identical search behaviour and scores**. Structural counts are
unchanged (inst1: 830 group-subject series, 42 distinct groups, 153 teachers,
sum(numberOfLessons) = 7,485; inst2-s3: 992 series, 54 groups, 178 teachers, 48 classrooms,
10,363 lesson slots).

The C# rule scripts in `season13-rules/` were scanned for personal names (Cyrillic
"Surname I.O." pattern) — none found; they reference only `facultySeason` aggregates.
