# Course registration data layer

Standard-library-only Python modules for course registration data.

- course_record.py: Course record with validation of code, title and seats.
- course_repo.py: In-memory CourseRepo with deterministic JSON snapshot and strict restore.
- course_service.py: CourseService with enrollment, drop, schedule and free-seat rules on top of the repo.

No network, file or time access is used.
