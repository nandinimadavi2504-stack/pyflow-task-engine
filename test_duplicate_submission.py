import uuid
import json
from examples.example_tasks import app

q = app.queue
client = q.client

test_id = "dedupe-test-" + str(uuid.uuid4())

before = q.size()

print("Queue before:", before)

first_id = q.enqueue(
    task_name="add",
    args=[10, 20],
    kwargs={},
    task_id=test_id
)

after_first = q.size()

second_id = q.enqueue(
    task_name="add",
    args=[10, 20],
    kwargs={},
    task_id=test_id
)

after_second = q.size()

print("\nFIRST SUBMISSION:", first_id)
print("SECOND SUBMISSION:", second_id)
print("After first:", after_first)
print("After second:", after_second)

passed = (
    first_id == second_id
    and after_first == before + 1
    and after_second == after_first
)

print("\nDUPLICATE PREVENTION:", "PASSED" if passed else "FAILED")

# Clean up only this test's task.
job = {
    "id": test_id,
    "task_name": "add",
    "args": [10, 20],
    "kwargs": {},
    "status": "PENDING"
}

client.lrem(q.queue_name, 0, json.dumps(job))
client.srem(q.queue_name + ":enqueued", test_id)
client.hdel(q.status_key, test_id)
client.hdel(q.result_key, test_id)
client.hdel(q.error_key, test_id)

print("Test task cleaned up.")
