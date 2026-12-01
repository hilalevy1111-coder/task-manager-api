from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from dependencies import get_current_user
from permissions import can_read_all, check_can_read, check_can_write, check_not_secretary

router = APIRouter(prefix="/projects", tags=["Projects"])


def get_project_or_404(project_id: int, db: Session) -> models.Project:
    project = db.get(models.Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.post("", response_model=schemas.ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(data: schemas.ProjectCreate, db: Session = Depends(get_db),
                   current_user: models.User = Depends(get_current_user)):
    check_not_secretary(current_user)
    project = models.Project(**data.model_dump(), owner_id=current_user.id)
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.get("", response_model=list[schemas.ProjectOut])
def get_projects(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    query = db.query(models.Project)
    if not can_read_all(current_user):
        query = query.filter(models.Project.owner_id == current_user.id)
    return query.order_by(models.Project.id).all()


@router.get("/{project_id}", response_model=schemas.ProjectOut)
def get_project(project_id: int, db: Session = Depends(get_db),
                current_user: models.User = Depends(get_current_user)):
    project = get_project_or_404(project_id, db)
    check_can_read(project.owner_id, current_user)
    return project


@router.put("/{project_id}", response_model=schemas.ProjectOut)
def update_project(project_id: int, data: schemas.ProjectUpdate, db: Session = Depends(get_db),
                   current_user: models.User = Depends(get_current_user)):
    project = get_project_or_404(project_id, db)
    check_can_write(project.owner_id, current_user)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return project


@router.delete("/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db),
                   current_user: models.User = Depends(get_current_user)):
    project = get_project_or_404(project_id, db)
    check_can_write(project.owner_id, current_user)
    if project.tasks:
        raise HTTPException(status_code=409, detail="Project has tasks - delete them first")
    db.delete(project)
    db.commit()
    return {"message": "Project deleted"}