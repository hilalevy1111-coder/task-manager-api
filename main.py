from fastapi import FastAPI
from routers import auth, users, projects, tasks, comments

app = FastAPI(title="Task Manager API")

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(projects.router)
app.include_router(tasks.router)
app.include_router(comments.router)


@app.get("/", tags=["Health"])
def root():
    return {"message": "Task Manager API is running. Go to /docs"}