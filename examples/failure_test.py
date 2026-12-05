from pyflow import PyFlow
from pyflow.worker import Worker

app = PyFlow("failure_demo")


@app.task(max_retries=2, retry_delay=1)
def failing_task():
    raise ValueError("Intentional test failure")


if __name__ == "__main__":
    result = failing_task.delay()

    print("Task ID:", result.id)
    print("Initial status:", app.queue.get_status(result.id))

    Worker(app).run_once()

    print("Final status:", app.queue.get_status(result.id))
