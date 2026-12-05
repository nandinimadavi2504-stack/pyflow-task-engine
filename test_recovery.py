import time
import uuid

from examples.example_tasks import app
from pyflow.worker.monitor import WorkerMonitor

queue = app.queue
worker_id = "crash-test-" + str(uuid.uuid4())

queue.register_worker(worker_id)

task_id = queue.enqueue("add", [10, 20], {})
job = queue.get_job(worker_id)

queue.update_worker_heartbeat(worker_id, ttl=1)

print("Worker ID:", worker_id)
print("Task ID:", task_id)
print("Jobs in processing:", queue.processing_size(worker_id))

print("\nSimulating worker crash...")
time.sleep(2)

print("Worker status:", queue.get_worker_status(worker_id))

monitor = WorkerMonitor(app)
recovered = monitor.monitor_once()

print("\nRecovery result:", recovered)
print("Jobs remaining in processing:", queue.processing_size(worker_id))
print("Jobs back in main queue:", queue.size())
print("Task status:", queue.get_status(task_id))
