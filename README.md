# Study Planner Web Application

**Software Engineering / Web Engineering Running Project – December 2026**

A browser-based app for managing subjects, assignments, exams, completion status, and deadlines. The application uses **Python's standard library** (`http.server`, `sqlite3`) for the backend, plain HTML/CSS/JavaScript for the interface, and **no software framework**.

## Start the app

1. Install Python 3.10+ from python.org (if not installed).
2. Extract this ZIP and open a terminal inside `StudyPlanner_Python_Project`.
3. Run: `python app.py`
4. Open: `http://127.0.0.1:8000`

No `pip install` is needed.

The database `study_planner.db` is created automatically in the project folder. You can choose another port: `python app.py --port 8010`.

## Run tests

`python -m unittest discover -s tests -v`

Tests create a separate temporary database. They do not modify your normal data.

## Implemented use cases

- Add Subject and View Subjects
- Add Assignment / Add Exam, including Set Due Date
- Mark Task as Completed / Mark Task as Pending
- View Tasks and Deadlines / View Upcoming Tasks

## Code organization

- `app.py`: application startup
- `planner/models.py`: Subject and Task entity classes
- `planner/repository.py`: SQLite persistence
- `planner/service.py`: validation and control logic
- `planner/server.py`: HTTP boundary and routes
- `static/*`: browser interface
- `tests/*`: unit/integration API tests

## Academic submission checklist

The course requires (1) a completed main PDF document, (2) a public GitHub repository with the application, and (3) a publicly accessible demonstration video. Put the GitHub and video links **at the end of the Abstract page** of your final report. The report must document each use case in the main use-case diagram, including scenarios and sequence diagrams. Do not claim independent user acceptance testing until it has been completed.

This is a local academic demonstration, not a production multi-user hosting service. Do not expose it publicly without additional security work.
