from examples.example_tasks import app

q = app.queue
client = q.client

target = "8bbb2915-29df-4d71-b9f4-a135d87486e4"

print("APPLICATION QUEUE:", q.queue_name)
print("QUEUE SIZE:", q.size())

print("\nAPPLICATION REDIS KEYS")

for key in sorted(client.scan_iter(match="pyflow:my_first_app*")):
    kind = client.type(key)
    name = key.decode() if isinstance(key, bytes) else key

    print("\nKey:", name)
    print("Type:", kind)

    if kind == "list":
        items = client.lrange(key, 0, -1)
        print("Length:", len(items))

        for item in items:
            if target in item:
                print("TARGET TASK FOUND IN THIS LIST")

    elif kind == "set":
        print("Members:", client.scard(key))
        print("Target in set:", client.sismember(key, target))

    elif kind == "hash":
        print("Entries:", client.hlen(key))
        print("Target value:", client.hget(key, target))

print("\nTARGET STATUS:", q.get_status(target))
