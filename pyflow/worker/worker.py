import time
import uuid
from concurrent.futures import ThreadPoolExecutor

from pyflow.worker.executor import TaskExecutor


class Worker:
    def __init__(self, app, poll_interval=1, concurrency=1, worker_id=None):
        self.app = app
        self.executor = TaskExecutor(app)
        self.poll_interval = poll_interval
        self.concurrency = concurrency
        self.worker_id = worker_id or str(uuid.uuid4())
        self.running = False

    def _repository(self):
        return getattr(self.app, "repository", None)

    def recover_jobs(self, previous_worker_id=None):
        target_worker_id = previous_worker_id or self.worker_id
        recovered = self.app.queue.recover_processing_jobs(target_worker_id)
        print(f"Recovered jobs: {recovered}")
        return recovered

    def execute_job(self, job):
        task_id = job["id"]
        task = self.app.registry.get(job["task_name"])
        repository = self._repository()

        self.app.queue.update_status(task_id, "RUNNING")
        if repository is not None:
            repository.update_status(task_id, "RUNNING")

        for attempt in range(task.max_retries + 1):
            try:
                result = self.executor.execute(job)

            except Exception as error:
                if attempt < task.max_retries:
                    print(
                        f"Task failed. Retry {attempt + 1}/"
                        f"{task.max_retries} in {task.retry_delay} seconds."
                    )
                    time.sleep(task.retry_delay)
                else:
                    self.app.queue.update_error(task_id, error)
                    self.app.queue.update_status(task_id, "FAILED")

                    if repository is not None:
                        repository.update_error(task_id, error)
                        repository.update_status(task_id, "FAILED")

                    self.app.queue.acknowledge_job(job, self.worker_id)
                    print(f"Task status: FAILED ({task_id})")
                    print(f"Error: {error}")
                    return False

            else:
                self.app.queue.update_result(task_id, result)
                self.app.queue.update_status(task_id, "SUCCESS")

                if repository is not None:
                    repository.update_result(task_id, result)
                    repository.update_status(task_id, "SUCCESS")

                self.app.queue.acknowledge_job(job, self.worker_id)
                print(f"Task status: SUCCESS ({task_id})")
                print(f"Result saved to Redis: {result}")
                return True

        return False

    def run_once(self):
        job = self.app.queue.get_job(self.worker_id)

        if job is None:
            return False

        self.execute_job(job)
        return True

    def run_forever(self):
        self.running = True
        self.app.queue.register_worker(self.worker_id)

        heartbeat_interval = 10
        recovery_interval = 15
        last_heartbeat = 0
        last_recovery_check = 0

        print(f"PyFlow Worker started: {self.worker_id}")

        try:
            with ThreadPoolExecutor(max_workers=self.concurrency) as executor:
                futures = set()

                while self.running:
                    current_time = time.time()

                    if current_time - last_heartbeat >= heartbeat_interval:
                        self.app.queue.update_worker_heartbeat(
                            self.worker_id,
                            ttl=30
                        )
                        last_heartbeat = current_time
                        print("Worker heartbeat updated.")

                    if current_time - last_recovery_check >= recovery_interval:
                        recovery_results = (
                            self.app.queue.recover_all_inactive_workers()
                        )

                        if recovery_results:
                            print(
                                f"Recovered inactive workers: "
                                f"{recovery_results}"
                            )

                        last_recovery_check = current_time

                    completed = {
                        future for future in futures if future.done()
                    }

                    for future in completed:
                        future.result()

                    futures -= completed

                    while self.running and len(futures) < self.concurrency:
                        job = self.app.queue.get_job(self.worker_id)

                        if job is None:
                            break

                        futures.add(
                            executor.submit(self.execute_job, job)
                        )

                    time.sleep(self.poll_interval)

        except KeyboardInterrupt:
            print("\nWorker stopping...")

        finally:
            self.running = False
            print("PyFlow Worker stopped.")

    def stop(self):
        self.running = False
