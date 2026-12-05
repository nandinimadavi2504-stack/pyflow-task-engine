import json

from pyflow import PyFlow
from pyflow.queue.serializer import serialize_job, deserialize_job


app = PyFlow("test_app")


@app.task
def add(a, b):
    return a + b


def test_task_registration():
    assert "add" in app.tasks


def test_task_execution():
    assert add.run(10, 20) == 30


def test_task_call():
    assert add(2, 3) == 5


def test_registry_lookup():
    assert app.registry.get("add") is add


def test_task_list():
    assert "add" in app.registry.list_tasks()


def test_delay_submits_job():
    class FakeQueue:
        def enqueue(self, task_name, args=None, kwargs=None):
            assert task_name == "add"
            assert args == (10, 20)
            assert kwargs == {}
            return "test-job-123"

    original_queue = add.queue
    try:
        add.queue = FakeQueue()
        result = add.delay(10, 20)
        assert result.id == "test-job-123"
    finally:
        add.queue = original_queue


def test_job_serialization():
    job = {
        "id": "123",
        "task_name": "add",
        "args": [10, 20],
        "kwargs": {},
        "status": "pending"
    }

    encoded = serialize_job(job)
    decoded = deserialize_job(encoded)

    assert decoded == job
