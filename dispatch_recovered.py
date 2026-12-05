from examples.example_tasks import app
from pyflow.worker.outbox_dispatcher import OutboxDispatcher

dispatcher = OutboxDispatcher(app)

print("Dispatching recovered tasks...")
published = dispatcher.dispatch_once()

print("\nEvents published:", published)
print("Redis pending queue:", app.queue.size())

print("\nRedis task statuses:")
for task_id in [
    "b8486502-2b8d-4367-8526-df23647a2ffc",
    "5c691f38-e484-457f-b451-db452a98bb90",
    "c6a1cc7a-7d44-48c4-a27d-647bc96d271b",
    "fcf14f4a-fe5e-4e4b-ba40-1815229ad07e"
]:
    print(task_id, "->", app.queue.get_status(task_id))
