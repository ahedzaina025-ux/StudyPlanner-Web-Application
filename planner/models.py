"""Entity classes for the Study Planner application."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Subject:
    id: int
    name: str


@dataclass(frozen=True)
class Task:
    id: int
    subject_id: int
    subject_name: str
    title: str
    kind: str
    due_date: str
    status: str
