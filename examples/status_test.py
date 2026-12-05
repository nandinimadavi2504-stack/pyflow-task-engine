from pyflow import PyFlow
from pyflow.worker import Worker

app = PyFlow("status_demo")


@app.task
def add(a, b):
    return a + b


if __name__ == "__main__":
    result = add.delay(10, 20)

    print("Task submitted!")
    print("Task ID:", result.id)

    print("Status before execution:", app.queue.get_status(result.id))

    worker = Worker(app)
    worker.run_once()

    print("Status after execution:", app.queue.get_status(result.id))
