from examples.example_tasks import app
from pyflow.worker.worker import Worker

worker = Worker(app, concurrency=1)

processed = 0

while app.queue.size() > 0:
    if worker.run_once():
        processed += 1
    else:
        break

print("\nProcessing completed.")
print("Jobs processed:", processed)
print("Remaining Redis jobs:", app.queue.size())
print("Remaining processing jobs:", app.queue.processing_size(worker.worker_id))
