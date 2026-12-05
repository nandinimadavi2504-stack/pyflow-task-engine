from examples.example_tasks import app
from pyflow.worker.outbox_dispatcher import OutboxDispatcher

task_id = "8bbb2915-29df-4d71-b9f4-a135d87486e4"

dispatcher = OutboxDispatcher(app)

print("Redis queue before:", app.queue.size())

published = dispatcher.dispatch_once()

print("Events published:", published)
print("Redis queue after:", app.queue.size())
print("Redis task status:", app.queue.get_status(task_id))

remaining = [
    event for event in app.repository.get_unpublished_events()
    if event["task_id"] == task_id
]

print("Remaining unpublished events for task:", len(remaining))
