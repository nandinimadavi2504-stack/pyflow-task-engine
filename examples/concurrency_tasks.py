import time
from pyflow import PyFlow

app = PyFlow("concurrency_demo")


@app.task
def task_one():
    print("Task 1 started")
    time.sleep(3)
    print("Task 1 completed")
    return "Result 1"


@app.task
def task_two():
    print("Task 2 started")
    time.sleep(3)
    print("Task 2 completed")
    return "Result 2"


@app.task
def task_three():
    print("Task 3 started")
    time.sleep(3)
    print("Task 3 completed")
    return "Result 3"


if __name__ == "__main__":
    task_one.delay()
    task_two.delay()
    task_three.delay()

    print("Three tasks submitted to Redis!")
    print("Queue size:", app.queue.size())
