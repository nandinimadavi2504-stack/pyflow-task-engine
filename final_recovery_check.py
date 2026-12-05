from pyflow.database.connection import Database
from psycopg2.extras import RealDictCursor
from examples.example_tasks import app

task_ids = [
    "b8486502-2b8d-4367-8526-df23647a2ffc",
    "5c691f38-e484-457f-b451-db452a98bb90",
    "c6a1cc7a-7d44-48c4-a27d-647bc96d271b",
    "fcf14f4a-fe5e-4e4b-ba40-1815229ad07e"
]

db = Database()

with db.transaction() as conn:
    with conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute("""
            SELECT task_id, task_name, status, result
            FROM tasks
            WHERE task_id = ANY(%s)
            ORDER BY created_at
        """, (task_ids,))
        records = cursor.fetchall()

print("\nFINAL TASK VERIFICATION")

for task in records:
    redis_status = app.queue.get_status(task["task_id"])
    redis_result = app.queue.get_result(task["task_id"])

    print(
        f"{task['task_name']} | "
        f"PostgreSQL: {task['status']} | "
        f"Redis: {redis_status} | "
        f"DB result: {task['result']} | "
        f"Redis result: {redis_result}"
    )

print("\nQueue pending:", app.queue.size())
print("Queue processing:", app.queue.processing_size())
