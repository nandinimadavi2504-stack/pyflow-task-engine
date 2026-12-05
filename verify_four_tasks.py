from pyflow.database.connection import Database

task_ids = [
    "b8486502-2b8d-4367-8526-df23647a2ffc",
    "5c691f38-e484-457f-b451-db452a98bb90",
    "c6a1cc7a-7d44-48c4-a27d-647bc96d271b",
    "fcf14f4a-fe5e-4e4b-ba40-1815229ad07e"
]

db = Database()

with db.transaction() as conn:
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT status, COUNT(*)
            FROM tasks
            WHERE task_id = ANY(%s)
            GROUP BY status
            """,
            (task_ids,)
        )
        print("Final task counts:", cur.fetchall())
