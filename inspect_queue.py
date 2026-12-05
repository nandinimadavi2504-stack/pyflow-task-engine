import json
from examples.example_tasks import app

jobs = app.queue.client.lrange(app.queue.queue_name, 0, -1)

print("Total pending jobs:", len(jobs))
print("\nQueued task details:")

for item in jobs:
    job = json.loads(item)
    print(
        "ID:", job["id"],
        "| Task:", job["task_name"],
        "| Args:", job.get("args", [])
    )
