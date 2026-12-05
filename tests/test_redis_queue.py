import uuid

from pyflow.queue.redis_queue import RedisQueue


def create_test_queue():
    queue_name = f"pyflow:test:{uuid.uuid4()}"
    return RedisQueue(queue_name=queue_name)


def test_redis_connection():
    queue = create_test_queue()
    assert queue.ping() is True


def test_enqueue_and_get_job():
    queue = create_test_queue()

    task_id = queue.enqueue("add", [10, 20], {})

    assert queue.size() == 1

    job = queue.get_job()

    assert job["id"] == task_id
    assert job["task_name"] == "add"
    assert job["args"] == [10, 20]
    assert job["kwargs"] == {}
    assert queue.size() == 0


def test_enqueue_sets_pending_status():
    queue = create_test_queue()

    task_id = queue.enqueue("add", [10, 20], {})

    assert queue.get_status(task_id) == "PENDING"


def test_result_storage():
    queue = create_test_queue()
    task_id = str(uuid.uuid4())

    queue.update_result(task_id, 30)

    assert queue.get_result(task_id) == 30


def test_error_storage():
    queue = create_test_queue()
    task_id = str(uuid.uuid4())

    queue.update_error(task_id, "Test error")

    assert queue.get_error(task_id) == "Test error"

def test_acknowledge_job():
    queue = create_test_queue()

    task_id = queue.enqueue("add", [10, 20], {})
    job = queue.get_job()

    assert queue.processing_size() == 1

    removed = queue.acknowledge_job(job)

    assert removed == 1
    assert queue.processing_size() == 0
    assert queue.get_status(task_id) == "PENDING"


def test_recover_processing_jobs():
    queue = create_test_queue()

    queue.enqueue("add", [10, 20], {})
    queue.enqueue("multiply", [3, 4], {})

    first_job = queue.get_job()
    second_job = queue.get_job()

    assert queue.size() == 0
    assert queue.processing_size() == 2

    recovered = queue.recover_processing_jobs()

    assert recovered == 2
    assert queue.size() == 2
    assert queue.processing_size() == 0


def test_processing_size():
    queue = create_test_queue()

    queue.enqueue("add", [10, 20], {})

    assert queue.processing_size() == 0

    job = queue.get_job()

    assert queue.processing_size() == 1

    queue.acknowledge_job(job)

    assert queue.processing_size() == 0


def test_workers_have_separate_processing_queues():
    queue = create_test_queue()

    queue.enqueue("add", [10, 20], {})
    queue.enqueue("multiply", [3, 4], {})

    job_a = queue.get_job("worker-A")
    job_b = queue.get_job("worker-B")

    assert queue.processing_size("worker-A") == 1
    assert queue.processing_size("worker-B") == 1

    assert job_a["task_name"] == "add"
    assert job_b["task_name"] == "multiply"


def test_worker_recovery_is_isolated():
    queue = create_test_queue()

    queue.enqueue("add", [10, 20], {})
    queue.enqueue("multiply", [3, 4], {})

    job_a = queue.get_job("worker-A")
    job_b = queue.get_job("worker-B")

    recovered = queue.recover_processing_jobs("worker-A")

    assert recovered == 1
    assert queue.processing_size("worker-A") == 0
    assert queue.processing_size("worker-B") == 1
    assert queue.size() == 1


def test_worker_can_recover_previous_worker_jobs():
    queue = create_test_queue()

    queue.enqueue("add", [10, 20], {})

    old_worker_id = "old-worker-123"
    job = queue.get_job(old_worker_id)

    assert queue.processing_size(old_worker_id) == 1

    recovered = queue.recover_processing_jobs(old_worker_id)

    assert recovered == 1
    assert queue.processing_size(old_worker_id) == 0
    assert queue.size() == 1


def test_worker_heartbeat():
    queue = create_test_queue()

    queue.update_worker_heartbeat("worker-123")

    assert queue.is_worker_alive("worker-123") is True


def test_unknown_worker_is_not_alive():
    queue = create_test_queue()

    assert queue.is_worker_alive("unknown-worker") is False


def test_worker_status_is_alive():
    queue = create_test_queue()

    queue.update_worker_heartbeat("worker-123")

    assert queue.get_worker_status("worker-123") == "ALIVE"


def test_worker_status_is_inactive():
    queue = create_test_queue()

    assert queue.get_worker_status("unknown-worker") == "INACTIVE"


def test_inactive_worker_jobs_are_recovered():
    queue = create_test_queue()

    worker_id = "crashed-worker"

    queue.enqueue("add", [10, 20], {})
    queue.get_job(worker_id)

    assert queue.processing_size(worker_id) == 1
    assert queue.get_worker_status(worker_id) == "INACTIVE"

    recovered = queue.recover_inactive_worker_jobs(worker_id)

    assert recovered == 1
    assert queue.processing_size(worker_id) == 0
    assert queue.size() == 1


def test_active_worker_jobs_are_not_recovered():
    queue = create_test_queue()

    worker_id = "active-worker"

    queue.enqueue("add", [10, 20], {})
    queue.get_job(worker_id)
    queue.update_worker_heartbeat(worker_id)

    recovered = queue.recover_inactive_worker_jobs(worker_id)

    assert recovered == 0
    assert queue.processing_size(worker_id) == 1


def test_recovered_job_status_resets_to_pending():
    queue = create_test_queue()

    worker_id = "crashed-worker"
    task_id = queue.enqueue("add", [10, 20], {})

    queue.get_job(worker_id)
    queue.update_status(task_id, "RUNNING")

    queue.recover_processing_jobs(worker_id)

    assert queue.get_status(task_id) == "PENDING"


def test_register_worker():
    queue = create_test_queue()

    queue.register_worker("worker-123")

    assert "worker-123" in queue.list_workers()


def test_multiple_workers_registration():
    queue = create_test_queue()

    queue.register_worker("worker-A")
    queue.register_worker("worker-B")

    workers = queue.list_workers()

    assert "worker-A" in workers
    assert "worker-B" in workers


def test_monitor_workers_detects_active_and_inactive_workers():
    queue = create_test_queue()

    queue.register_worker("worker-A")
    queue.register_worker("worker-B")

    queue.update_worker_heartbeat("worker-A")

    results = queue.monitor_workers()

    assert results["worker-A"]["status"] == "ALIVE"
    assert results["worker-B"]["status"] == "INACTIVE"


def test_monitor_workers_counts_pending_jobs():
    queue = create_test_queue()

    worker_id = "worker-A"

    queue.register_worker(worker_id)
    queue.enqueue("add", [10, 20], {})
    queue.get_job(worker_id)

    results = queue.monitor_workers()

    assert results[worker_id]["pending_jobs"] == 1
    assert results[worker_id]["status"] == "INACTIVE"


def test_recover_all_inactive_workers():
    queue = create_test_queue()

    queue.register_worker("crashed-worker")
    queue.enqueue("add", [10, 20], {})
    queue.get_job("crashed-worker")

    results = queue.recover_all_inactive_workers()

    assert results == {"crashed-worker": 1}
    assert queue.processing_size("crashed-worker") == 0
    assert queue.size() == 1


def test_recovery_skips_active_workers():
    queue = create_test_queue()

    queue.register_worker("active-worker")
    queue.enqueue("add", [10, 20], {})
    queue.get_job("active-worker")
    queue.update_worker_heartbeat("active-worker")

    results = queue.recover_all_inactive_workers()

    assert results == {}
    assert queue.processing_size("active-worker") == 1
    assert queue.size() == 0

