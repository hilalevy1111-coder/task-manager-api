from fastapi import HTTPException, status
import models
from enums import Role


def is_admin(user: models.User) -> bool:
    return user.role == Role.admin.value


def can_read_all(user: models.User) -> bool:
    """Admin and secretary can READ all data."""
    return user.role in (Role.admin.value, Role.secretary.value)


def forbidden() -> HTTPException:
    return HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have permission")


def check_can_read(owner_id: int, user: models.User) -> None:
    """Admin/secretary read everything; a regular user reads only what is theirs."""
    if not can_read_all(user) and owner_id != user.id:
        raise forbidden()


def check_can_write(owner_id: int, user: models.User) -> None:
    """Admin writes everything; secretary writes nothing; a user writes only what is theirs."""
    if is_admin(user):
        return
    if user.role == Role.secretary.value or owner_id != user.id:
        raise forbidden()


def check_not_secretary(user: models.User) -> None:
    """For creating new things: the secretary is read-only."""
    if user.role == Role.secretary.value:
        raise forbidden()