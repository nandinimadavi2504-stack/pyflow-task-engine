from pyflow import PyFlow

app = PyFlow("my_first_app")


@app.task
def add(a, b):
    return a + b


@app.task
def multiply(a, b):
    return a * b


@app.task(name="welcome_user")
def welcome(name):
    return f"Welcome to PyFlow, {name}!"


@app.task(max_retries=2, retry_delay=1)
def failing_task():
    raise ValueError("Intentional test failure")


if __name__ == "__main__":
    print("Registered Tasks:", app.registry.list_tasks())
    print("Direct addition:", add.run(10, 20))
    result = add.delay(10, 20)
    print("Task submitted!")
    print("Task ID:", result.id)
    print("Queue size:", app.queue.size())
