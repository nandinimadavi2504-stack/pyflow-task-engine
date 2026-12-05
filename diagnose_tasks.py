from pyflow.database.connection import Database
from psycopg2.extras import RealDictCursor
from examples.example_tasks import app

db = Database()

with db.transaction() as conn:
    with conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute("""
            SELECT task_id, task_name, status, created_at
            FROM tasks
            WHERE status = 'PENDING'
            ORDER BY created_at DESC
        """)
        pending = cursor.fetchall()

print("PENDING TASK DETAILS")

for task in pending:
    redis_status = app.queue.get_status(task["task_id"])

    print(
        "ID:", task["task_id"],
        "| Task:", task["task_name"],
        "| Redis:", redis_status,
        "| Created:", task["created_at"]
    )

with db.transaction() as conn:
    with conn.cursor() as cursor:
        cursor.execute("""
            SELECT
                COUNT(*) FILTER (WHERE published = FALSE),
                COUNT(*) FILTER (WHERE published = TRUE)
            FROM task_outbox
        """)
        print("\nOutbox counts (unpublished, published):", cursor.fetchone())
