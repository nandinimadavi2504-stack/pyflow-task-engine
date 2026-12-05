import json
import uuid
import redis


class RedisQueue:
    def __init__(self, url="redis://localhost:6379/0", queue_name="pyflow:default"):
        self.client = redis.Redis.from_url(url, decode_responses=True)

        self.queue_name = queue_name + ":queue"
        self.processing_prefix = queue_name + ":processing:"
        self.status_key = queue_name + ":statuses"
        self.result_key = queue_name + ":results"
        self.error_key = queue_name + ":errors"

    def get_processing_key(self, worker_id="default"):
        return self.processing_prefix + worker_id

    def enqueue(self, task_name, args=None, kwargs=None, task_id=None):
        job = {
            "id": task_id or str(uuid.uuid4()),
            "task_name": task_name,
            "args": args or [],
            "kwargs": kwargs or {},
            "status": "PENDING"
        }

        self.enqueued_key = getattr(
            self,
            "enqueued_key",
            self.queue_name + ":enqueued"
        )

        script = """
        local existing_status = redis.call(
            'HGET', KEYS[2], ARGV[1]
        )

        if existing_status then
            return 0
        end

        if redis.call('SISMEMBER', KEYS[3], ARGV[1]) == 1 then
            return 0
        end

        redis.call('RPUSH', KEYS[1], ARGV[2])
        redis.call('HSET', KEYS[2], ARGV[1], 'PENDING')
        redis.call('SADD', KEYS[3], ARGV[1])

        return 1
        """

        self.client.eval(
            script,
            3,
            self.queue_name,
            self.status_key,
            self.enqueued_key,
            job["id"],
            json.dumps(job)
        )

        return job["id"]


    def get_job(self, worker_id="default"):
        job_data = self.client.lmove(
            self.queue_name,
            self.get_processing_key(worker_id),
            "LEFT",
            "RIGHT"
        )

        if job_data is None:
            return None

        return json.loads(job_data)

    def acknowledge_job(self, job, worker_id="default"):
        self.enqueued_key = getattr(
            self,
            "enqueued_key",
            self.queue_name + ":enqueued"
        )

        script = """
        local removed = redis.call(
            'LREM', KEYS[1], 1, ARGV[1]
        )

        if removed > 0 then
            local status = redis.call(
                'HGET', KEYS[2], ARGV[2]
            )

            if status == 'SUCCESS' or status == 'FAILED' then
                redis.call('SREM', KEYS[3], ARGV[2])
            end
        end

        return removed
        """

        return self.client.eval(
            script,
            3,
            self.get_processing_key(worker_id),
            self.status_key,
            self.enqueued_key,
            json.dumps(job),
            job["id"]
        )


    def recover_processing_jobs(self, worker_id="default"):
        processing_key = self.get_processing_key(worker_id)
        recovered = 0

        while True:
            job_data = self.client.rpoplpush(
                processing_key,
                self.queue_name
            )

            if job_data is None:
                break

            job = json.loads(job_data)
            self.update_status(job["id"], "PENDING")

            recovered += 1

        return recovered
    def size(self):
        return self.client.llen(self.queue_name)

    def processing_size(self, worker_id="default"):
        return self.client.llen(self.get_processing_key(worker_id))

    def ping(self):
        return self.client.ping()

    def update_status(self, task_id, status):
        self.client.hset(self.status_key, task_id, status)

    def get_status(self, task_id):
        return self.client.hget(self.status_key, task_id)

    def update_result(self, task_id, result):
        self.client.hset(
            self.result_key,
            task_id,
            json.dumps(result, default=str)
        )
        self.client.hdel(self.error_key, task_id)

    def get_result(self, task_id):
        result = self.client.hget(self.result_key, task_id)

        if result is None:
            return None

        return json.loads(result)

    def update_error(self, task_id, error):
        self.client.hset(self.error_key, task_id, str(error))

    def get_error(self, task_id):
        return self.client.hget(self.error_key, task_id)


    def update_worker_heartbeat(self, worker_id, ttl=30):
        heartbeat_key = f"{self.processing_prefix}heartbeat:{worker_id}"
        self.client.set(heartbeat_key, "ALIVE", ex=ttl)

    def is_worker_alive(self, worker_id):
        heartbeat_key = f"{self.processing_prefix}heartbeat:{worker_id}"
        return self.client.exists(heartbeat_key) == 1


    def get_worker_status(self, worker_id):
        if self.is_worker_alive(worker_id):
            return "ALIVE"

        return "INACTIVE"


    def get_worker_pending_jobs(self, worker_id):
        return self.processing_size(worker_id)


    def recover_inactive_worker_jobs(self, worker_id):
        status = self.get_worker_status(worker_id)

        if status == "ALIVE":
            return 0

        pending_jobs = self.get_worker_pending_jobs(worker_id)

        if pending_jobs == 0:
            return 0

        return self.recover_processing_jobs(worker_id)



    def register_worker(self, worker_id):
        workers_key = self.processing_prefix + "workers"
        self.client.sadd(workers_key, worker_id)

    def list_workers(self):
        workers_key = self.processing_prefix + "workers"
        return list(self.client.smembers(workers_key))


    def monitor_workers(self):
        results = {}

        for worker_id in self.list_workers():
            status = self.get_worker_status(worker_id)
            pending_jobs = self.get_worker_pending_jobs(worker_id)

            results[worker_id] = {
                "status": status,
                "pending_jobs": pending_jobs
            }

        return results


    def recover_all_inactive_workers(self):
        recovery_results = {}

        for worker_id in self.list_workers():
            if self.get_worker_status(worker_id) == "INACTIVE":
                recovered = self.recover_inactive_worker_jobs(worker_id)

                if recovered > 0:
                    recovery_results[worker_id] = recovered

        return recovery_results


