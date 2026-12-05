from pyflow import PyFlow
from pyflow.worker import Worker

app = PyFlow("error_demo")


@app.task(max_retries=2, retry_delay=1)
def failing_task():
    raise ValueError("Intentional test failure")


result = failing_task.delay()

print("Task ID:", result.id)

worker = Worker(app)
worker.run_once()

print("Final status:", app.queue.get_status(result.id))
print("Stored result:", app.queue.get_result(result.id))
print("Stored error:", app.queue.get_error(result.id))
