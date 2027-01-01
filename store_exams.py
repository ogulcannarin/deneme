"""Exam section: recording results once the candidate has no hours left."""

from store_core import BaseRecords, clean_text


class ExamMixin(BaseRecords):
    '''Exam records; mixed into Store.'''

    def record_exam(self, candidate_id: int, kind: str, passed: bool) -> int:
        '''Record an exam result and return its id.

        Raises KeyError for an unknown candidate and ValueError while the
        candidate still has remaining hours. Nothing is saved when refused.
        '''
        clean_kind = clean_text(kind, 'exam kind')
        self._ensure_exists('candidates', candidate_id, 'candidate')
        remaining = self.remaining_hours(candidate_id)
        if remaining > 0:
            raise ValueError(f'{remaining} hours remaining')
        with self._conn:
            cursor = self._conn.execute(
                'INSERT INTO exams (candidate_id, kind, passed) VALUES (?, ?, ?)',
                (candidate_id, clean_kind, 1 if passed else 0),
            )
        return int(cursor.lastrowid)

    def exam_results(self, candidate_id: int) -> list[tuple[str, bool]]:
        '''Return (kind, passed) pairs in recording order.

        Raises KeyError for an unknown candidate.
        '''
        self._ensure_exists('candidates', candidate_id, 'candidate')
        rows = self._conn.execute(
            'SELECT kind, passed FROM exams WHERE candidate_id = ? ORDER BY id',
            (candidate_id,),
        ).fetchall()
        return [(kind, bool(passed)) for kind, passed in rows]
