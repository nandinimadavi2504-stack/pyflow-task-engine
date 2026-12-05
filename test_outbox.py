from examples.example_tasks import app
from pyflow.worker.outbox_dispatcher import OutboxDispatcher

# Create a task and its PostgreSQL outbox event
result = app.tasks["add"].delay(10, 20)

print("Task ID:", result.id)

# Check pending outbox events
events = app.repository.get_unpublished_events()
print("Unpublished events:", len(events))

# Dispatch pending events to Redis
dispatcher = OutboxDispatcher(app)
published = dispatcher.dispatch_once()

print("Events published:", published)
print("Redis queue size:", app.queue.size())

# Verify PostgreSQL task record
task = app.repository.get_task(result.id)
print("PostgreSQL task status:", task["status"])
