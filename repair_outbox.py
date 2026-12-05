from pyflow.database.connection import Database

db = Database()

with db.transaction() as conn:
    with conn.cursor() as cursor:
        cursor.execute("""
            INSERT INTO task_outbox (task_id, payload)
            SELECT
                t.task_id,
                jsonb_build_object(
                    'id', t.task_id,
                    'task_name', t.task_name,
                    'args', COALESCE(t.args, '[]'::jsonb),
                    'kwargs', COALESCE(t.kwargs, '{}'::jsonb),
                    'status', 'PENDING'
                )
            FROM tasks t
            WHERE t.status = 'PENDING'
              AND NOT EXISTS (
                  SELECT 1
                  FROM task_outbox o
                  WHERE o.task_id = t.task_id
              )
            RETURNING id, task_id
        """)

        repaired = cursor.fetchall()

print("Recovered outbox events:", len(repaired))

for event_id, task_id in repaired:
    print("Outbox ID:", event_id, "| Task ID:", task_id)
