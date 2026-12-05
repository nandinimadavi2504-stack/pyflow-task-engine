from examples.example_tasks import app
from pyflow.worker.monitor import WorkerMonitor

if __name__ == "__main__":
    monitor = WorkerMonitor(app, interval=15)
    monitor.run_forever()
