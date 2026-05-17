from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Response, status

from app.db import (
    check_database_connection,
    create_task,
    delete_task,
    fetch_tasks,
    initialize_database,
)
from app.models import Task, TaskCreate


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_database()
    yield


app = FastAPI(title="Task Notes API", lifespan=lifespan)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/ready")
def ready(response: Response) -> dict:
    if check_database_connection():
        return {"status": "ready"}

    response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return {"status": "not ready"}


@app.get("/api/tasks", response_model=list[Task])
def list_tasks() -> list[Task]:
    return [Task(**task) for task in fetch_tasks()]


@app.post("/api/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
def add_task(task: TaskCreate) -> Task:
    title = task.title.strip()
    if not title:
        raise HTTPException(status_code=400, detail="Task title cannot be empty.")

    return Task(**create_task(title))


@app.delete("/api/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_task(task_id: int) -> Response:
    if not delete_task(task_id):
        raise HTTPException(status_code=404, detail="Task not found.")

    return Response(status_code=status.HTTP_204_NO_CONTENT)
