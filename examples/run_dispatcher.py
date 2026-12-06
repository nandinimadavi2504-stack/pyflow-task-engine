from examples.example_tasks import app
from pyflow.worker.outbox_dispatcher import OutboxDispatcher

if __name__ == "__main__":
    dispatcher = OutboxDispatcher(
        app,
        poll_interval=2,
        batch_size=100
    )
    dispatcher.run_forever()