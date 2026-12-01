from datetime import datetime, date
from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from enums import Role, TaskStatus, TaskPriority


# ---------- Auth ----------
class RegisterRequest(BaseModel):
    name: str = Field(min_length=1)
    username: str = Field(min_length=3)
    email: EmailStr
    password: str = Field(min_length=6)
    # no "role" field on purpose: registration always gives role "user"


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Users ----------
class UserCreate(RegisterRequest):
    role: Role = Role.user          # only the admin uses this one


class RoleUpdate(BaseModel):
    role: Role


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    username: str
    email: EmailStr
    role: Role
    is_active: bool
    created_at: datetime
    # password_hash is NOT here, so it is never returned to the client


# ---------- Projects ----------
class ProjectCreate(BaseModel):
    name: str = Field(min_length=1)
    description: Optional[str] = None


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1)
    description: Optional[str] = None


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: Optional[str] = None
    owner_id: int
    created_at: datetime


# ---------- Tasks ----------
class TaskCreate(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    title: str = Field(min_length=1)
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.todo
    priority: TaskPriority = TaskPriority.low
    due_date: Optional[date] = None
    estimated_hours: Optional[int] = Field(default=None, gt=0)
    user_id: Optional[int] = None      # who the task belongs to (admin only can choose)
    project_id: Optional[int] = None


class TaskUpdate(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    title: Optional[str] = Field(default=None, min_length=1)
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    due_date: Optional[date] = None
    estimated_hours: Optional[int] = Field(default=None, gt=0)
    user_id: Optional[int] = None
    project_id: Optional[int] = None


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: Optional[str] = None
    status: TaskStatus
    priority: TaskPriority
    due_date: Optional[date] = None
    estimated_hours: Optional[int] = None
    user_id: int
    project_id: Optional[int] = None
    created_at: datetime


# ---------- Comments ----------
class CommentCreate(BaseModel):
    content: str = Field(min_length=1)


class CommentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    content: str
    task_id: int
    user_id: int
    created_at: datetime