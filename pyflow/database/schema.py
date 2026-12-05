from pyflow.database.connection import Database


def create_tasks_table():
    db = Database()

    with db.transaction() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    task_id VARCHAR(36) PRIMARY KEY,
                    task_name VARCHAR(255) NOT NULL,
                    status VARCHAR(20) NOT NULL,
                    args JSONB DEFAULT '[]'::jsonb,
                    kwargs JSONB DEFAULT '{}'::jsonb,
                    result JSONB,
                    error TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS task_outbox (
                    id BIGSERIAL PRIMARY KEY,
                    task_id VARCHAR(36) NOT NULL
                        REFERENCES tasks(task_id) ON DELETE CASCADE,
                    payload JSONB NOT NULL,
                    published BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    published_at TIMESTAMP
                );
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_task_outbox_unpublished
                ON task_outbox (id)
                WHERE published = FALSE;
            """)

    print("Tasks and outbox tables created successfully!")


if __name__ == "__main__":
    create_tasks_table()
