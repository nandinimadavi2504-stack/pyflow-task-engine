from examples.example_tasks import app

q = app.queue
client = q.client

print("APPLICATION QUEUE")
print("Queue name:", q.queue_name)
print("Queue size:", q.size())
print("Processing size:", q.processing_size())
print("Status key:", q.status_key)
print("Enqueued key:", getattr(q, "enqueued_key", "Not initialized"))

print("\nAPPLICATION KEYS")

for key in sorted(client.scan_iter(match="pyflow:my_first_app*")):
    name = key.decode() if isinstance(key, bytes) else key
    kind = client.type(key)
    kind = kind.decode() if isinstance(kind, bytes) else kind

    print("\nKey:", name)
    print("Type:", kind)

    if kind == "list":
        print("Length:", client.llen(key))
        print("Contents:", client.lrange(key, 0, 10))

    elif kind == "set":
        print("Members:", client.scard(key))

    elif kind == "hash":
        print("Entries:", client.hlen(key))
