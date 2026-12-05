from pyflow.database.connection import Database

db = Database()

try:
    with db.transaction() as conn:
        with conn.cursor() as cursor:
            cursor.execute("INVALID SQL COMMAND")

except Exception as error:
    print("Database error caught:", type(error).__name__)

print("Connection closed:", db.connection is None)
print("Rollback test completed!")
