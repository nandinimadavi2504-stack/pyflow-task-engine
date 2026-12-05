import json
from examples.example_tasks import app

q = app.queue
client = q.client

queue_key = q.queue_name
dedupe_key = queue_key + ":enqueued"
target = "8bbb2915-29df-4d71-b9f4-a135d87486e4"

jobs = client.lrange(queue_key, 0, -1)

print("QUEUE SIZE:", len(jobs))
print("DEDUPLICATION SET SIZE:", client.scard(dedupe_key))
print("TARGET IN DEDUPLICATION SET:", client.sismember(dedupe_key, target))

print("\nQUEUED TASKS")

for index, raw in enumerate(jobs, start=1):
    job = json.loads(raw)
    print(
        index,
        "| ID:", job.get("id"),
        "| Task:", job.get("task_name"),
        "| Status:", job.get("status"),
        "| TARGET:", job.get("id") == target
    )

print("\nTARGET STATUS:", q.get_status(target))
