from examples.example_tasks import app

task = app.tasks["add"]

queue_before = app.queue.size()

result = task.delay(100, 200)

queue_after = app.queue.size()

record = app.repository.get_task(result.id)
events = app.repository.get_unpublished_events()

matching_events = [
    event for event in events
    if event["task_id"] == result.id
]

print("Task ID:", result.id)
print("PostgreSQL status:", record["status"])
print("Matching unpublished outbox events:", len(matching_events))
print("Redis queue before:", queue_before)
print("Redis queue after:", queue_after)
