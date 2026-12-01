from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from dependencies import get_current_user, require_roles
from enums import Role
from permissions import check_can_read
from security import hash_password

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("", response_model=list[schemas.UserOut])
def get_users(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(Role.admin, Role.secretary)),
):
    return db.query(models.User).order_by(models.User.id).all()


@router.get("/{user_id}", response_model=schemas.UserOut)
def get_user(user_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    check_can_read(user_id, current_user)   # a user can see only themselves
    user = db.get(models.User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.post("", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED)
def create_user(
    data: schemas.UserCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(Role.admin)),
):
    taken = db.query(models.User).filter(
        or_(models.User.username == data.username, models.User.email == data.email)
    ).first()
    if taken:
        raise HTTPException(status_code=400, detail="Username or email already exists")
    user = models.User(
        name=data.name,
        username=data.username,
        email=data.email,
        password_hash=hash_password(data.password),
        role=data.role.value,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.put("/{user_id}/role", response_model=schemas.UserOut)
def change_role(
    user_id: int,
    data: schemas.RoleUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(Role.admin)),
):
    user = db.get(models.User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.role = data.role.value
    db.commit()
    db.refresh(user)
    return user


@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(Role.admin)),
):
    user = db.get(models.User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.tasks or user.projects or user.comments:
        raise HTTPException(status_code=409, detail="User has tasks/projects/comments - cannot delete")
    db.delete(user)
    db.commit()
    return {"message": "User deleted"}