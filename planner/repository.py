"""SQLite persistence, written with Python's standard library only."""
import sqlite3
from .models import Subject, Task


class SQLiteRepository:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.initialize()

    def connection(self):
        db = sqlite3.connect(self.db_path)
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA foreign_keys = ON')
        return db

    def initialize(self):
        with self.connection() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS subjects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE COLLATE NOCASE
                );
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    subject_id INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    kind TEXT NOT NULL CHECK(kind IN ('assignment', 'exam')),
                    due_date TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending'
                        CHECK(status IN ('pending','completed')),
                    FOREIGN KEY(subject_id) REFERENCES subjects(id)
                );
            ''')

    def add_subject(self, name):
        with self.connection() as db:
            cursor = db.execute('INSERT INTO subjects(name) VALUES(?)', (name,))
            return Subject(cursor.lastrowid, name)

    def list_subjects(self):
        with self.connection() as db:
            rows = db.execute('SELECT id,name FROM subjects ORDER BY name').fetchall()
        return [Subject(**dict(r)) for r in rows]

    def subject_exists(self, subject_id):
        with self.connection() as db:
            return db.execute('SELECT 1 FROM subjects WHERE id = ?', (subject_id,)).fetchone() is not None

    def add_task(self, subject_id, title, kind, due_date):
        with self.connection() as db:
            cursor = db.execute('''
                INSERT INTO tasks (subject_id,title,kind,due_date)
                VALUES (?,?,?,?)
            ''', (subject_id, title, kind, due_date))
            task_id = cursor.lastrowid
        return self.get_task(task_id)

    def get_task(self, task_id):
        with self.connection() as db:
            row = db.execute('''SELECT t.id,t.subject_id,s.name AS subject_name,
                t.title,t.kind,t.due_date,t.status
                FROM tasks t JOIN subjects s ON s.id=t.subject_id
                WHERE t.id = ?''', (task_id,)).fetchone()
        return Task(**dict(row)) if row else None

    def list_tasks(self):
        with self.connection() as db:
            rows = db.execute('''SELECT t.id,t.subject_id,s.name AS subject_name,
                t.title,t.kind,t.due_date,t.status
                FROM tasks t JOIN subjects s ON s.id=t.subject_id
                ORDER BY t.due_date,t.id''').fetchall()
        return [Task(**dict(row)) for row in rows]

    def update_status(self, task_id, status):
        with self.connection() as db:
            cursor = db.execute('UPDATE tasks SET status=? WHERE id=?', (status, task_id))
            if cursor.rowcount == 0:
                return None
        return self.get_task(task_id)
