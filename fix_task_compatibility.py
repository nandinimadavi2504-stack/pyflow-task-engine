from pathlib import Path

path = Path("pyflow/core/task.py")
source = path.read_text(encoding="utf-8")

source = source.replace(
    "import uuid\n",
    "import uuid\nimport inspect\n"
)

source = source.replace(
    "        if self.repository is not None:\n",
    """        supports_task_id = (
            "task_id" in inspect.signature(
                self.queue.enqueue
            ).parameters
        )

        if self.repository is not None and supports_task_id:
"""
)

path.write_text(source, encoding="utf-8")
print("Task queue compatibility updated.")
