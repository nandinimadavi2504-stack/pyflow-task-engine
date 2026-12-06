from examples.example_tasks import app
from pyflow.worker.worker import Worker

if __name__ == "__main__":
    worker = Worker(
        app,
        poll_interval=1,
        concurrency=2
    )
    worker.run_forever()
