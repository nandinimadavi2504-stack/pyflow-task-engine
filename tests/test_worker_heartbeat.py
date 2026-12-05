import threading
import time
import uuid

from pyflow.queue.redis_queue import RedisQueue
from pyflow.worker.worker import Worker


class FakeApp:
    name = "heartbeat-test"

    def __init__(self):
        self.queue = RedisQueue(
            queue_name=f"pyflow:heartbeat-test:{uuid.uuid4()}"
        )


def test_running_worker_updates_heartbeat():
    app = FakeApp()
    worker = Worker(app, poll_interval=0.1)

    worker_thread = threading.Thread(target=worker.run_forever)
    worker_thread.start()

    try:
        time.sleep(1)

        assert app.queue.is_worker_alive(worker.worker_id) is True
    finally:
        worker.stop()
        worker_thread.join(timeout=5)

    assert not worker_thread.is_alive()
