"""
main.py - the API itself: the URLs (endpoints) and what each one does.

This file connects the other two:
  - models.py   -> checks what the client sent
  - database.py -> reads and writes the data
Run with:  uvicorn main:app --reload
"""
import sqlite3

from fastapi import FastAPI, HTTPException

import database as db
from models import ProjectCreate, TaskCreate, TaskUpdate, UserCreate

app = FastAPI(title="Team Task Manager")

db.create_tables()


# ---------- Helpers ----------

def get_or_404(table: str, item_id: int):
    """Get one row, or answer the client with 404 Not Found."""
    item = db.fetch_one(table, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail=f"{table[:-1]} {item_id} not found")
    return item


def check_links(user_id, project_id):
    """Make sure the user and project a task points to really exist."""
    if user_id is not None:
        get_or_404("users", user_id)
    if project_id is not None:
        get_or_404("projects", project_id)


# ---------- Users ----------

@app.post("/users", status_code=201)
def create_user(user: UserCreate):
    try:
        new_id = db.execute(
            "INSERT INTO users (name, email) VALUES (?, ?)",
            (user.name, user.email),
        )
    except sqlite3.IntegrityError:            # the email is UNIQUE
        raise HTTPException(status_code=400, detail="Email already exists")
    return db.fetch_one("users", new_id)


@app.get("/users")
def list_users():
    return db.fetch_all("users")


@app.get("/users/{user_id}")
def get_user(user_id: int):
    return get_or_404("users", user_id)


@app.delete("/users/{user_id}")
def delete_user(user_id: int):
    get_or_404("users", user_id)
    db.execute("DELETE FROM users WHERE id = ?", (user_id,))
    return {"message": f"User {user_id} deleted"}


# ---------- Projects ----------

@app.post("/projects", status_code=201)
def create_project(project: ProjectCreate):
    new_id = db.execute(
        "INSERT INTO projects (name, description) VALUES (?, ?)",
        (project.name, project.description),
    )
    return db.fetch_one("projects", new_id)


@app.get("/projects")
def list_projects():
    return db.fetch_all("projects")


@app.get("/projects/{project_id}")
def get_project(project_id: int):
    return get_or_404("projects", project_id)


# ---------- Tasks ----------

@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate):
    check_links(task.user_id, task.project_id)
    new_id = db.execute(
        """INSERT INTO tasks (title, description, status, priority, user_id, project_id)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (task.title, task.description, task.status, task.priority,
         task.user_id, task.project_id),
    )
    return db.fetch_one("tasks", new_id)


@app.get("/tasks")
def list_tasks():
    return db.fetch_all("tasks")


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    return get_or_404("tasks", task_id)


@app.put("/tasks/{task_id}")
def update_task(task_id: int, changes: TaskUpdate):
    get_or_404("tasks", task_id)
    fields = changes.model_dump(exclude_unset=True)   # only what the client sent
    if not fields:
        raise HTTPException(status_code=400, detail="Nothing to update")
    check_links(fields.get("user_id"), fields.get("project_id"))

    # Build "status = ?, priority = ?" from the field names.
    # The names come from TaskUpdate (our code), the values go through ? (safe).
    set_part = ", ".join(f"{name} = ?" for name in fields)
    values = list(fields.values()) + [task_id]
    db.execute(f"UPDATE tasks SET {set_part} WHERE id = ?", values)
    return db.fetch_one("tasks", task_id)


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    get_or_404("tasks", task_id)
    db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    return {"message": f"Task {task_id} deleted"}