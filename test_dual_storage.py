from examples.example_tasks import app

result = app.tasks["add"].delay(10, 20)

print("Task submitted successfully!")
print("Task ID:", result.id)

postgres_task = app.repository.get_task(result.id)
redis_status = app.queue.get_status(result.id)

print("\nPostgreSQL record:")
print("Task name:", postgres_task["task_name"])
print("Status:", postgres_task["status"])
print("Arguments:", postgres_task["args"])

print("\nRedis record:")
print("Status:", redis_status)

print("\nTask IDs match:", postgres_task["task_id"] == result.id)
