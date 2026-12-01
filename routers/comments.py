from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from dependencies import get_current_user
from permissions import check_can_read, check_can_write

router = APIRouter(tags=["Comments"])


@router.post("/tasks/{task_id}/comments", response_model=schemas.CommentOut,
             status_code=status.HTTP_201_CREATED)
def add_comment(task_id: int, data: schemas.CommentCreate, db: Session = Depends(get_db),
                current_user: models.User = Depends(get_current_user)):
    task = db.get(models.Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    check_can_write(task.user_id, current_user)
    # the author is always the logged-in user - not something the client sends
    comment = models.Comment(content=data.content, task_id=task_id, user_id=current_user.id)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


@router.get("/tasks/{task_id}/comments", response_model=list[schemas.CommentOut])
def get_comments(task_id: int, db: Session = Depends(get_db),
                 current_user: models.User = Depends(get_current_user)):
    task = db.get(models.Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    check_can_read(task.user_id, current_user)
    return (db.query(models.Comment)
            .filter(models.Comment.task_id == task_id)
            .order_by(models.Comment.created_at, models.Comment.id)
            .all())


@router.delete("/comments/{comment_id}")
def delete_comment(comment_id: int, db: Session = Depends(get_db),
                   current_user: models.User = Depends(get_current_user)):
    comment = db.get(models.Comment, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    check_can_write(comment.user_id, current_user)   # admin, or the comment's author
    db.delete(comment)
    db.commit()
    return {"message": "Comment deleted"}