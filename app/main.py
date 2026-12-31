"""Task Manager HTTP API."""
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.store import TaskStore


class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=200)

    @field_validator("title")
    @classmethod
    def clean_title(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("title cannot be blank")
        return value


class TaskUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str | None = Field(default=None, min_length=1, max_length=200)
    completed: bool | None = None

    @field_validator("title")
    @classmethod
    def clean_title(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return TaskCreate.clean_title(value)


class Task(BaseModel):
    id: int
    title: str
    completed: bool


def create_app(
    db_path: str | None = None,
    version: str | None = None,
    environment: str | None = None,
) -> FastAPI:
    store = TaskStore(db_path or os.getenv("DATABASE_PATH", "./data/tasks.db"))
    app_version = version or os.getenv("APP_VERSION", "1.0.0-local")
    app_env = environment or os.getenv("APP_ENV", "local")

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        store.initialize()
        yield

    api = FastAPI(title="Task Manager API", version=app_version, lifespan=lifespan)

    @api.get("/health", tags=["System"], summary="Service readiness")
    def health() -> dict:
        with store.connect() as conn:
            conn.execute("SELECT 1").fetchone()
        return {"status": "ok"}

    @api.get("/version", tags=["System"])
    def get_version() -> dict:
        return {"version": app_version, "environment": app_env}

    @api.get("/tasks", response_model=list[Task], tags=["Tasks"])
    def list_tasks() -> list[dict]:
        return store.list()

    @api.get("/tasks/{task_id}", response_model=Task, tags=["Tasks"])
    def get_task(task_id: int) -> dict:
        task = store.get(task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        return task

    @api.post("/tasks", response_model=Task, status_code=201, tags=["Tasks"])
    def add_task(payload: TaskCreate) -> dict:
        return store.create(payload.title)

    @api.patch("/tasks/{task_id}", response_model=Task, tags=["Tasks"])
    def update_task(task_id: int, payload: TaskUpdate) -> dict:
        if payload.title is None and payload.completed is None:
            raise HTTPException(status_code=422, detail="Provide at least one field")
        task = store.update(task_id, payload.title, payload.completed)
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        return task

    @api.delete(
        "/tasks/{task_id}",
        status_code=status.HTTP_204_NO_CONTENT,
        response_class=Response,
        tags=["Tasks"],
    )
    def delete_task(task_id: int) -> None:
        if not store.delete(task_id):
            raise HTTPException(
                status_code=404, detail="Task not found"
            )

    return api


app = create_app()
