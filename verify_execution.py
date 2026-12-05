from examples.example_tasks import app
from pyflow.database.connection import Database
from psycopg2.extras import RealDictCursor

db = Database()

with db.transaction() as conn:
    with conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute("""
            SELECT task_id, task_name, status, result, error
            FROM tasks
            ORDER BY created_at DESC
            LIMIT 20
        """)
        tasks = cursor.fetchall()

print("\nPOSTGRESQL TASK RESULTS")

for task in tasks:
    redis_status = app.queue.get_status(task["task_id"])

    print(
        f"Task: {task['task_name']} | "
        f"DB: {task['status']} | "
        f"Redis: {redis_status} | "
        f"Result: {task['result']}"
    )

print("\nQUEUE STATUS")
print("Pending jobs:", app.queue.size())
print("Processing jobs:", app.queue.processing_size())
