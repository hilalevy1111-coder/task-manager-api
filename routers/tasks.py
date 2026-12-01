from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from dependencies import get_current_user
from enums import TaskStatus, TaskPriority
from permissions import (can_read_all, is_admin, forbidden,
                         check_can_read, check_can_write, check_not_secretary)

router = APIRouter(prefix="/tasks", tags=["Tasks"])


def get_task_or_404(task_id: int, db: Session) -> models.Task:
    task = db.get(models.Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


def check_links(data: dict, db: Session, current_user: models.User) -> None:
    """Checks that the user and project the task points to exist and are allowed."""
    if data.get("user_id") is not None and not db.get(models.User, data["user_id"]):
        raise HTTPException(status_code=404, detail="User not found")
    if data.get("project_id") is not None:
        project = db.get(models.Project, data["project_id"])
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        check_can_write(project.owner_id, current_user)  # a user can add tasks only to their own project


@router.post("", response_model=schemas.TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(data: schemas.TaskCreate, db: Session = Depends(get_db),
                current_user: models.User = Depends(get_current_user)):
    check_not_secretary(current_user)
    task_data = data.model_dump()
    if not is_admin(current_user):
        # a regular user can create tasks only for themselves
        if task_data["user_id"] not in (None, current_user.id):
            raise forbidden()
        task_data["user_id"] = current_user.id
    elif task_data["user_id"] is None:
        task_data["user_id"] = current_user.id
    check_links(task_data, db, current_user)

    task = models.Task(**task_data)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.get("", response_model=list[schemas.TaskOut])
def get_tasks(
    status_filter: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
    project_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    query = db.query(models.Task)
    if not can_read_all(current_user):
        query = query.filter(models.Task.user_id == current_user.id)
    if status_filter:
        query = query.filter(models.Task.status == status_filter.value)
    if priority:
        query = query.filter(models.Task.priority == priority.value)
    if project_id:
        query = query.filter(models.Task.project_id == project_id)
    return query.order_by(models.Task.id).all()


@router.get("/{task_id}", response_model=schemas.TaskOut)
def get_task(task_id: int, db: Session = Depends(get_db),
             current_user: models.User = Depends(get_current_user)):
    task = get_task_or_404(task_id, db)
    check_can_read(task.user_id, current_user)
    return task


@router.put("/{task_id}", response_model=schemas.TaskOut)
def update_task(task_id: int, data: schemas.TaskUpdate, db: Session = Depends(get_db),
                current_user: models.User = Depends(get_current_user)):
    task = get_task_or_404(task_id, db)
    check_can_write(task.user_id, current_user)

    changes = data.model_dump(exclude_unset=True)   # only the fields that were actually sent
    if "user_id" in changes and not is_admin(current_user) and changes["user_id"] != current_user.id:
        raise forbidden()                            # only admin can move a task to someone else
    if changes.get("user_id") is None:
        changes.pop("user_id", None)                 # user_id cannot be empty
    check_links(changes, db, current_user)

    for field, value in changes.items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db),
                current_user: models.User = Depends(get_current_user)):
    task = get_task_or_404(task_id, db)
    check_can_write(task.user_id, current_user)
    db.delete(task)       # its comments are deleted too (cascade)
    db.commit()
    return {"message": "Task deleted"}