import uuid
from pyflow.database.repository import TaskRepository

repo = TaskRepository()

task_id = str(uuid.uuid4())

repo.create_task(
    task_id=task_id,
    task_name="add",
    args=[10, 20],
    kwargs={}
)

repo.update_status(task_id, "SUCCESS")
repo.update_result(task_id, 30)

task = repo.get_task(task_id)

print("Task saved and retrieved successfully!")
print("Task ID:", task["task_id"])
print("Task name:", task["task_name"])
print("Status:", task["status"])
print("Arguments:", task["args"])
print("Result:", task["result"])
