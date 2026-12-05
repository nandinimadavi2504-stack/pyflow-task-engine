import os
import psycopg2
from dotenv import load_dotenv
from contextlib import contextmanager

load_dotenv()


class Database:
    def __init__(self):
        self.connection = None

    def connect(self):
        self.connection = psycopg2.connect(
            host=os.getenv("POSTGRES_HOST"),
            port=os.getenv("POSTGRES_PORT"),
            database=os.getenv("POSTGRES_DB"),
            user=os.getenv("POSTGRES_USER"),
            password=os.getenv("POSTGRES_PASSWORD")
        )
        return self.connection

    @contextmanager
    def transaction(self):
        conn = self.connect()

        try:
            yield conn
            conn.commit()

        except Exception:
            conn.rollback()
            raise

        finally:
            self.close()

    def close(self):
        if self.connection:
            self.connection.close()
            self.connection = None
