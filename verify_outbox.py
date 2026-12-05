from examples.example_tasks import app

events = app.repository.get_unpublished_events()

print("Remaining unpublished events:", len(events))
print("Redis pending queue:", app.queue.size())

task = app.repository.get_task(
    "333ead47-e267-43e5-aede-c91afd4a56be"
)

print("Sample task exists:", task is not None)

if task:
    print("Sample task status:", task["status"])
