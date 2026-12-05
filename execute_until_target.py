from examples.example_tasks import app
from pyflow.worker import Worker

target_id = "8bbb2915-29df-4d71-b9f4-a135d87486e4"

worker = Worker(
    app,
    poll_interval=0,
    worker_id="manual-verification-worker"
)

print("Starting controlled task execution")
print("Initial queue size:", app.queue.size())

for number in range(20):
    status = app.queue.get_status(target_id)

    if status in ("SUCCESS", "FAILED"):
        break

    if not worker.run_once():
        print("Queue is empty.")
        break

    print("Jobs processed:", number + 1)
    print("Remaining queue:", app.queue.size())

print("\nTARGET TASK VERIFICATION")
print("Task ID:", target_id)
print("Redis status:", app.queue.get_status(target_id))
print("Redis result:", app.queue.get_result(target_id))

if app.repository is not None:
    task = app.repository.get_task(target_id)
    print("PostgreSQL status:", task["status"] if task else "NOT FOUND")
    print("PostgreSQL result:", task["result"] if task else None)
