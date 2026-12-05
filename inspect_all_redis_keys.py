from examples.example_tasks import app

client = app.queue.client

print("QUEUE NAME:", app.queue.queue_name)
print("QUEUE SIZE:", app.queue.size())
print("PROCESSING SIZE:", app.queue.processing_size())

print("\nALL PYFLOW REDIS KEYS")

for key in sorted(client.scan_iter(match="pyflow:my_first_app*")):
    name = key.decode() if isinstance(key, bytes) else key
    kind = client.type(key)
    kind = kind.decode() if isinstance(kind, bytes) else kind

    print("\nKEY:", name)
    print("TYPE:", kind)

    if kind == "list":
        print("VALUES:", client.lrange(key, 0, -1))
    elif kind == "set":
        print("MEMBERS:", client.scard(key))
    elif kind == "hash":
        print("ENTRIES:", client.hlen(key))
