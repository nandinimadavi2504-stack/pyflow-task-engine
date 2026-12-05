import uuid
from examples.example_tasks import app

q = app.queue
client = q.client

test_id = "completed-test-" + str(uuid.uuid4())

# Simulate a previously completed task.
q.update_status(test_id, "SUCCESS")

before = q.size()

result = q.enqueue(
    task_name="add",
    args=[10, 20],
    kwargs={},
    task_id=test_id
)

after = q.size()

print("Task status:", q.get_status(test_id))
print("Queue before:", before)
print("Queue after:", after)
print("Queue unchanged:", before == after)

passed = (
    q.get_status(test_id) == "SUCCESS"
    and before == after
)

print(
    "\nCOMPLETED TASK PROTECTION:",
    "PASSED" if passed else "FAILED"
)

client.hdel(q.status_key, test_id)
client.srem(q.queue_name + ":enqueued", test_id)
