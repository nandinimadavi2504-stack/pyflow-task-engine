from pyflow.database.connection import Database
from psycopg2.extras import RealDictCursor
from examples.example_tasks import app

db = Database()

with db.transaction() as conn:
    with conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute("""
            SELECT
                t.task_id,
                t.task_name,
                t.created_at,
                o.id AS outbox_id,
                o.published,
                o.payload
            FROM tasks t
            LEFT JOIN task_outbox o ON t.task_id = o.task_id
            WHERE t.status = 'PENDING'
            ORDER BY t.created_at DESC
        """)
        records = cursor.fetchall()

print("\nPENDING TASK AND OUTBOX INVESTIGATION")

for record in records:
    print("\nTask ID:", record["task_id"])
    print("Task name:", record["task_name"])
    print("Outbox ID:", record["outbox_id"])
    print("Outbox published:", record["published"])
    print("Redis status:", app.queue.get_status(record["task_id"]))
    print("Payload:", record["payload"])

