from pyflow.worker.worker import Worker


class FakeQueue:
    def __init__(self):
        self.recovered_worker_id = None

    def recover_processing_jobs(self, worker_id):
        self.recovered_worker_id = worker_id
        return 2


class FakeApp:
    name = "test-app"

    def __init__(self):
        self.queue = FakeQueue()


def test_worker_recovers_previous_worker_jobs():
    app = FakeApp()

    worker = Worker(
        app,
        worker_id="new-worker-456"
    )

    recovered = worker.recover_jobs(
        previous_worker_id="old-worker-123"
    )

    assert recovered == 2
    assert app.queue.recovered_worker_id == "old-worker-123"


def test_worker_recovers_own_jobs_by_default():
    app = FakeApp()

    worker = Worker(
        app,
        worker_id="worker-789"
    )

    recovered = worker.recover_jobs()

    assert recovered == 2
    assert app.queue.recovered_worker_id == "worker-789"
