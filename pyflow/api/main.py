from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from examples.example_tasks import app as pyflow_app


api = FastAPI(
    title="PyFlow Task Engine API",
    description="REST API for submitting and monitoring distributed tasks",
    version="0.1.0"
)


class TaskRequest(BaseModel):
    task_name: str
    args: list = Field(default_factory=list)
    kwargs: dict = Field(default_factory=dict)


@api.get("/health")
def health():
    try:
        redis_status = pyflow_app.queue.ping()
        return {
            "api": "healthy",
            "redis": "connected" if redis_status else "disconnected"
        }
    except Exception:
        return {
            "api": "healthy",
            "redis": "disconnected"
        }


@api.get("/tasks")
def list_tasks():
    return {
        "registered_tasks": pyflow_app.registry.list_tasks()
    }


@api.post("/tasks")
def submit_task(request: TaskRequest):
    try:
        task = pyflow_app.registry.get(request.task_name)
    except KeyError:
        raise HTTPException(
            status_code=404,
            detail=f"Task '{request.task_name}' not found"
        )

    result = task.delay(*request.args, **request.kwargs)

    return {
        "message": "Task submitted successfully",
        "task_id": result.id,
        "status": pyflow_app.queue.get_status(result.id)
    }


@api.get("/tasks/{task_id}")
def get_task_status(task_id: str):
    status = pyflow_app.queue.get_status(task_id)

    if status is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {
        "task_id": task_id,
        "status": status
    }


@api.get("/tasks/{task_id}/result")
def get_task_result(task_id: str):
    status = pyflow_app.queue.get_status(task_id)

    if status is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {
        "task_id": task_id,
        "status": status,
        "result": pyflow_app.queue.get_result(task_id),
        "error": pyflow_app.queue.get_error(task_id)
    }
