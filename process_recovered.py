from examples.example_tasks import app
from pyflow.worker.worker import Worker

worker = Worker(app, concurrency=1)

print("Processing recovered tasks...\n")

processed = 0

while app.queue.size() > 0:
    if worker.run_once():
        processed += 1

print("\nPROCESSING SUMMARY")
print("Jobs processed:", processed)
print("Remaining pending jobs:", app.queue.size())
print("Remaining processing jobs:", app.queue.processing_size())
