from examples.example_tasks import app

q = app.queue
client = q.client

task_id = "8bbb2915-29df-4d71-b9f4-a135d87486e4"

print("QUEUE SIZE:", q.size())
print("DEFAULT PROCESSING SIZE:", q.processing_size())

print("\nTARGET TASK")
print("Status:", q.get_status(task_id))
print("Result:", q.get_result(task_id))

enqueued_key = q.queue_name + ":enqueued"

print(
    "Present in deduplication set:",
    client.sismember(enqueued_key, task_id)
)

print("\nPROCESSING LISTS")

for key in client.scan_iter(match=q.processing_prefix + "*"):
    name = key.decode() if isinstance(key, bytes) else key
    print(name, "->", client.llen(key))
