"""Control/manager class: validation and application operations."""
from dataclasses import asdict
from datetime import date
import sqlite3


class InputError(ValueError):
    pass


class PlannerService:
    def __init__(self, repository):
        self.repository = repository

    @staticmethod
    def _text(value, label, limit=90):
        if not isinstance(value, str):
            raise InputError(f'{label} must be text.')
        cleaned = ' '.join(value.strip().split())
        if not cleaned or len(cleaned) > limit:
            raise InputError(f'{label} must contain 1-{limit} characters.')
        return cleaned

    def list_subjects(self):
        return [asdict(s) for s in self.repository.list_subjects()]

    def create_subject(self, data):
        name = self._text(data.get('name'), 'Subject name', 60)
        try:
            return asdict(self.repository.add_subject(name))
        except sqlite3.IntegrityError as e:
            raise InputError('This subject already exists.') from e

    def create_task(self, data):
        try:
            subject_id = int(data.get('subject_id'))
        except (ValueError, TypeError):
            raise InputError('Select a valid subject.')
        if not self.repository.subject_exists(subject_id):
            raise InputError('Subject not found.')
        title = self._text(data.get('title'), 'Task title', 100)
        kind = data.get('kind')
        if kind not in ('assignment', 'exam'):
            raise InputError('Task type must be assignment or exam.')
        due = data.get('due_date')
        if not isinstance(due, str):
            raise InputError('Enter a valid due date (YYYY-MM-DD).')
        try:
            parsed = date.fromisoformat(due)
            if parsed.isoformat() != due:
                raise ValueError('Invalid date format')
        except ValueError as e:
            raise InputError('Enter a valid due date (YYYY-MM-DD).') from e
        return asdict(self.repository.add_task(subject_id, title, kind, due))

    def list_tasks(self):
        return [asdict(t) for t in self.repository.list_tasks()]

    def upcoming_tasks(self):
        today = date.today().isoformat()
        return [t for t in self.list_tasks() if t['status'] == 'pending' and t['due_date'] >= today]

    def set_task_status(self, task_id, data):
        status = data.get('status')
        if status not in ('pending', 'completed'):
            raise InputError('Status must be pending or completed.')
        task = self.repository.update_status(task_id, status)
        if task is None:
            raise InputError('Task not found.')
        return asdict(task)
