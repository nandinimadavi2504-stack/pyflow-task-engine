import json
from psycopg2.extras import Json, RealDictCursor

from pyflow.database.connection import Database


class TaskRepository:

    def create_task(self, task_id, task_name, args, kwargs):
        db = Database()

        payload = {
            "id": task_id,
            "task_name": task_name,
            "args": args,
            "kwargs": kwargs,
            "status": "PENDING"
        }

        with db.transaction() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO tasks (task_id, task_name, status, args, kwargs)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        task_id,
                        task_name,
                        "PENDING",
                        Json(args),
                        Json(kwargs)
                    )
                )

                cursor.execute(
                    """
                    INSERT INTO task_outbox (task_id, payload)
                    VALUES (%s, %s)
                    """,
                    (task_id, Json(payload))
                )

    def get_unpublished_events(self, limit=100):
        db = Database()

        with db.transaction() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """
                    SELECT id, task_id, payload
                    FROM task_outbox
                    WHERE published = FALSE
                    ORDER BY id
                    LIMIT %s
                    """,
                    (limit,)
                )

                return [dict(row) for row in cursor.fetchall()]

    def mark_event_published(self, event_id):
        db = Database()

        with db.transaction() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE task_outbox
                    SET published = TRUE,
                        published_at = CURRENT_TIMESTAMP
                    WHERE id = %s
                    """,
                    (event_id,)
                )

    def update_status(self, task_id, status):
        db = Database()

        with db.transaction() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE tasks
                    SET status = %s, updated_at = CURRENT_TIMESTAMP
                    WHERE task_id = %s
                    """,
                    (status, task_id)
                )

    def update_result(self, task_id, result):
        db = Database()

        with db.transaction() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE tasks
                    SET result = %s, updated_at = CURRENT_TIMESTAMP
                    WHERE task_id = %s
                    """,
                    (
                        Json(result, dumps=lambda value: json.dumps(value, default=str)),
                        task_id
                    )
                )

    def update_error(self, task_id, error):
        db = Database()

        with db.transaction() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE tasks
                    SET error = %s, updated_at = CURRENT_TIMESTAMP
                    WHERE task_id = %s
                    """,
                    (str(error), task_id)
                )

    def get_task(self, task_id):
        db = Database()

        with db.transaction() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT * FROM tasks WHERE task_id = %s",
                    (task_id,)
                )
                task = cursor.fetchone()

                return dict(task) if task else None
