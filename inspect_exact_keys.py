from examples.example_tasks import app

queue = app.queue
client = queue.client

print("QUEUE CONFIGURATION")
print("Queue name:", queue.queue_name)
print("Status key:", getattr(queue, "status_key", "Not found"))
print("Enqueued key:", getattr(queue, "enqueued_key", "Not initialized"))
print("Pending queue size:", queue.size())
print("Processing size:", queue.processing_size())

print("\nALL REDIS KEYS")

for key in sorted(client.scan_iter(match="*")):
    name = key.decode() if isinstance(key, bytes) else key
    kind = client.type(key)
    kind = kind.decode() if isinstance(kind, bytes) else kind

    print(f"{name} | Type: {kind}")
