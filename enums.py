from enum import Enum


class Role(str, Enum):
    admin = "admin"          # can do everything
    secretary = "secretary"  # can read everything, cannot change anything
    user = "user"            # can access only their own data


class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"


class TaskPriority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"