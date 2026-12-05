from examples.retry_tasks import app, flaky_task
from pyflow.worker import Worker

print("Submitting a fresh retry test...")
result = flaky_task.delay()
print("Task ID:", result.id)

print("\nStarting worker...")
worker = Worker(app)
worker.run_once()
