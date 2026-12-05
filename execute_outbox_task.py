from examples.example_tasks import app
from pyflow.worker.worker import Worker

task_id = "8bbb2915-29df-4d71-b9f4-a135d87486e4"

worker = Worker(app, concurrency=1)

job = app.queue.get_job(worker.worker_id)

if job is None:
    print("No job found.")
elif job["id"] != task_id:
    print("A different job was retrieved:", job["id"])
    print("Recovering it to the queue.")
    app.queue.acknowledge_job(job, worker.worker_id)
    app.queue.enqueue(
        task_name=job["task_name"],
        args=job["args"],
        kwargs=job["kwargs"],
        task_id=job["id"]
    )
else:
    worker.execute_job(job)

record = app.repository.get_task(task_id)

print("\nFINAL RESULT")
print("PostgreSQL status:", record["status"])
print("PostgreSQL result:", record["result"])
print("Redis status:", app.queue.get_status(task_id))
print("Redis result:", app.queue.get_result(task_id))
