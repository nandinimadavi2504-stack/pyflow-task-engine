from examples.example_tasks import app

q = app.queue
client = q.client

print("REDIS CONNECTION")
print("Host:", client.connection_pool.connection_kwargs.get("host"))
print("Port:", client.connection_pool.connection_kwargs.get("port"))
print("Database:", client.connection_pool.connection_kwargs.get("db"))

print("\nQUEUE DETAILS")
print("Queue name:", repr(q.queue_name))
print("Queue type:", client.type(q.queue_name))
print("Queue length:", client.llen(q.queue_name))

print("\nALL MATCHING KEYS")
keys = sorted(client.scan_iter(match="pyflow:my_first_app*"))

for key in keys:
    print(repr(key), "->", client.type(key))

print("\nTOTAL MATCHING KEYS:", len(keys))
