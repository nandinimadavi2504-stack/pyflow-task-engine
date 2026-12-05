from examples.example_tasks import app
from pyflow.worker import Worker

if __name__ == "__main__":
    worker = Worker(app)
    worker.run_forever()
