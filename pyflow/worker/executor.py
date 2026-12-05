class TaskExecutor:
    def __init__(self, app):
        self.app = app

    def execute(self, job):
        task_name = job["task_name"]
        args = job.get("args", [])
        kwargs = job.get("kwargs", {})

        task = self.app.registry.get(task_name)

        print(f"\nExecuting task: {task_name}")
        print(f"Task ID: {job['id']}")

        result = task.run(*args, **kwargs)

        print("Task completed successfully!")
        print(f"Result: {result}")

        return result
