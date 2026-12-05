import json
from examples.example_tasks import app

client = app.queue.client
prefix = app.queue.queue_name

print("REDIS QUEUE INSPECTION")
print("Queue name:", prefix)
print("Queue length:", app.queue.size())
print("Processing jobs:", app.queue.processing_size())

print("\nRELATED REDIS KEYS")

for key in sorted(client.scan_iter(match=prefix + "*")):
    key_type = client.type(key)

    if isinstance(key, bytes):
        key = key.decode()

    if isinstance(key_type, bytes):
        key_type = key_type.decode()

    print("\nKey:", key, "| Type:", key_type)

    if key_type == "list":
        for item in client.lrange(key, 0, -1):
            if isinstance(item, bytes):
                item = item.decode()
            try:
                job = json.loads(item)
                print("  Job ID:", job.get("id"))
                print("  Task:", job.get("task_name"))
            except Exception:
                print("  Value:", item)

    elif key_type == "hash":
        print("  Entries:", client.hlen(key))

print("\nTARGET TASK STATUS")
task_id = "8bbb2915-29df-4d71-b9f4-a135d87486e4"
print("Redis status:", app.queue.get_status(task_id))
print("Redis result:", app.queue.get_result(task_id))
