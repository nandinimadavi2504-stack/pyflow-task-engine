from pyflow.core.task import Task
from pyflow.core.registry import TaskRegistry
from pyflow.queue.redis_queue import RedisQueue
from pyflow.database.repository import TaskRepository


class PyFlow:
    def __init__(
        self,
        name="pyflow",
        redis_url="redis://localhost:6379/0"
    ):
        self.name = name
        self.registry = TaskRegistry()

        self.queue = RedisQueue(
            url=redis_url,
            queue_name=f"pyflow:{name}"
        )

        self.repository = TaskRepository()

    @property
    def tasks(self):
        return self.registry.tasks

    def task(
        self,
        func=None,
        *,
        name=None,
        max_retries=3,
        retry_delay=2
    ):
        def decorator(function):
            registered_task = Task(
                function,
                queue=self.queue,
                repository=self.repository,
                name=name,
                max_retries=max_retries,
                retry_delay=retry_delay
            )

            self.registry.register(registered_task)
            return registered_task

        if func is not None:
            return decorator(func)

        return decorator

