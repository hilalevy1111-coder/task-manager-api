"""
models.py - the shape of the data the client is allowed to send.

Pydantic checks every request against these classes.
If something is missing or has the wrong type, FastAPI returns
an error automatically (status 422), before our code even runs.
"""
from typing import Literal, Optional

from pydantic import BaseModel

# Literal = "only these exact values are allowed"
Status = Literal["todo", "in_progress", "done"]
Priority = Literal["low", "medium", "high"]


# ---------- Users ----------

class UserCreate(BaseModel):
    name: str
    email: str


# ---------- Projects ----------

class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None   # optional: may be missing


# ---------- Tasks ----------

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    status: Status = "todo"          # default if the client doesn't send it
    priority: Priority = "medium"
    user_id: Optional[int] = None    # a task may have no one assigned yet
    project_id: int                  # required: every task belongs to a project


class TaskUpdate(BaseModel):
    """For PUT: every field is optional, so the client can change only one."""
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[Status] = None
    priority: Optional[Priority] = None
    user_id: Optional[int] = None
    project_id: Optional[int] = None