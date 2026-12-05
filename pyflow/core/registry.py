class TaskRegistry:
    def __init__(self):
        self.tasks = {}

    def register(self, task):
        if task.name in self.tasks:
            raise ValueError(f"Task '{task.name}' already registered")

        self.tasks[task.name] = task
        return task

    def get(self, name):
        if name not in self.tasks:
            raise KeyError(f"Task '{name}' not found")

        return self.tasks[name]

    def list_tasks(self):
        return list(self.tasks.keys())
