from pathlib import Path
import re

path = Path("pyflow/queue/redis_queue.py")
source = path.read_text(encoding="utf-8")

new_enqueue = '''    def enqueue(self, task_name, args=None, kwargs=None, task_id=None):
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
'''

new_acknowledge = '''    def acknowledge_job(self, job, worker_id="default"):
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
'''

source, count1 = re.subn(
    r'    def enqueue\(self, task_name, args=None, kwargs=None, task_id=None\):.*?(?=\n    def get_job\()',
    lambda match: new_enqueue + "\n",
    source,
    count=1,
    flags=re.S
)

source, count2 = re.subn(
    r'    def acknowledge_job\(self, job, worker_id="default"\):.*?(?=\n    def recover_processing_jobs\()',
    lambda match: new_acknowledge + "\n",
    source,
    count=1,
    flags=re.S
)

if count1 != 1 or count2 != 1:
    raise RuntimeError(
        f"Patch stopped safely. enqueue matches={count1}, "
        f"acknowledge matches={count2}. File was not changed."
    )

path.write_text(source, encoding="utf-8")

print("RedisQueue deduplication patch applied.")
print("Updated methods: enqueue(), acknowledge_job()")
