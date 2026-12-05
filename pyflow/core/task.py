import uuid
import inspect


class AsyncResult:
    def __init__(self, task_id):
        self.id = task_id

    def __repr__(self):
        return f"AsyncResult(id={self.id})"


class Task:
    def __init__(
        self,
        func,
        queue=None,
        repository=None,
        name=None,
        max_retries=3,
        retry_delay=2
    ):
        self.func = func
        self.name = name or func.__name__
        self.queue = queue
        self.repository = repository
        self.max_retries = max_retries
        self.retry_delay = retry_delay

        self.__name__ = func.__name__
        self.__doc__ = func.__doc__

    def __call__(self, *args, **kwargs):
        return self.func(*args, **kwargs)

    def run(self, *args, **kwargs):
        return self.func(*args, **kwargs)

    def delay(self, *args, **kwargs):
        if self.queue is None:
            raise RuntimeError("Task queue is not configured")

        task_id = str(uuid.uuid4())

        # With PostgreSQL configured, save the task and its
        # outbox event together. The dispatcher handles Redis.
        supports_task_id = (
            "task_id" in inspect.signature(
                self.queue.enqueue
            ).parameters
        )

        if self.repository is not None and supports_task_id:
            self.repository.create_task(
                task_id=task_id,
                task_name=self.name,
                args=list(args),
                kwargs=kwargs
            )

            return AsyncResult(task_id)

        # Without a repository, retain direct queue delivery.
        try:
            queued_task_id = self.queue.enqueue(
                task_name=self.name,
                args=args,
                kwargs=kwargs,
                task_id=task_id
            )

        except TypeError as error:
            if "unexpected keyword argument 'task_id'" not in str(error):
                raise

            queued_task_id = self.queue.enqueue(
                task_name=self.name,
                args=args,
                kwargs=kwargs
            )

        return AsyncResult(queued_task_id or task_id)

    def apply_async(self, args=None, kwargs=None):
        return self.delay(*(args or []), **(kwargs or {}))
