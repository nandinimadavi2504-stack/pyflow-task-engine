from examples.example_tasks import app

q = app.queue
client = q.client

print("QUEUE:", q.queue_name)
print("QUEUE SIZE:", q.size())

print("\nALL PROCESSING-RELATED KEYS")

for key in sorted(client.scan_iter(match="*processing*")):
    name = key.decode() if isinstance(key, bytes) else key
    kind = client.type(key)

    print("\nKey:", name)
    print("Type:", kind)

    if kind == "list":
        print("Length:", client.llen(key))
    elif kind == "string":
        print("Value:", client.get(key))
    elif kind == "hash":
        print("Entries:", client.hlen(key))
    elif kind == "set":
        print("Members:", client.scard(key))
    else:
        print("No additional inspection.")

print("\nTARGET TASK STATUS:", q.get_status(
    "8bbb2915-29df-4d71-b9f4-a135d87486e4"
))
