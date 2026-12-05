from pyflow import PyFlow
from pyflow.worker import Worker

app = PyFlow("result_demo")


@app.task
def add(a, b):
    return a + b


# Submit task
result = add.delay(10, 20)

print("Task ID:", result.id)
print("Before execution:", app.queue.get_status(result.id))

# Execute task
worker = Worker(app)
worker.run_once()

# Retrieve saved information
print("After execution:", app.queue.get_status(result.id))
print("Stored result:", app.queue.get_result(result.id))
print("Stored error:", app.queue.get_error(result.id))
