"""Lesson section: scheduling with clash checks and completion."""

from store_core import (
    CLASH_ORDER,
    LESSON_LENGTH,
    TIME_FORMAT,
    BaseRecords,
    parse_when,
)


class LessonMixin(BaseRecords):
    '''Lesson records; mixed into Store.'''

    def schedule_lesson(
        self, candidate_id: int, instructor_id: int, vehicle_id: int, when: str
    ) -> int:
        '''Schedule a one-hour lesson and return its id.

        Raises ValueError when the instructor, vehicle or candidate is busy
        in an overlapping hour, and KeyError for unknown ids. Nothing is
        saved when the lesson is refused.
        '''
        start = parse_when(when)
        self._ensure_exists('candidates', candidate_id, 'candidate')
        self._ensure_exists('instructors', instructor_id, 'instructor')
        self._ensure_exists('vehicles', vehicle_id, 'vehicle')
        rows = self._conn.execute(
            'SELECT instructor_id, vehicle_id, candidate_id, starts_at '
            'FROM lessons WHERE instructor_id = ? OR vehicle_id = ? '
            'OR candidate_id = ?',
            (instructor_id, vehicle_id, candidate_id),
        ).fetchall()
        busy: set[str] = set()
        for row_instructor, row_vehicle, row_candidate, starts_at in rows:
            other = parse_when(starts_at)
            if abs(other - start) >= LESSON_LENGTH:
                continue
            if row_instructor == instructor_id:
                busy.add('instructor')
            if row_vehicle == vehicle_id:
                busy.add('vehicle')
            if row_candidate == candidate_id:
                busy.add('candidate')
        for label in CLASH_ORDER:
            if label in busy:
                raise ValueError(
                    f'{label} busy at {start.strftime(TIME_FORMAT)}'
                )
        with self._conn:
            cursor = self._conn.execute(
                'INSERT INTO lessons '
                '(candidate_id, instructor_id, vehicle_id, starts_at, done) '
                'VALUES (?, ?, ?, ?, 0)',
                (candidate_id, instructor_id, vehicle_id,
                 start.strftime(TIME_FORMAT)),
            )
        return int(cursor.lastrowid)

    def complete_lesson(self, lesson_id: int) -> None:
        '''Mark a scheduled lesson as done, exactly once.

        Raises KeyError for an unknown lesson and ValueError when it is
        already done.
        '''
        row = self._conn.execute(
            'SELECT done FROM lessons WHERE id = ?', (lesson_id,)
        ).fetchone()
        if row is None:
            raise KeyError(f'unknown lesson {lesson_id}')
        with self._conn:
            cursor = self._conn.execute(
                'UPDATE lessons SET done = 1 WHERE id = ? AND done = 0',
                (lesson_id,),
            )
            if cursor.rowcount == 0:
                raise ValueError('lesson already done')
