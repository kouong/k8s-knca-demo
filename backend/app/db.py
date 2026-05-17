import os
import time
from contextlib import closing

import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()


DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "tasknotes")
DB_USER = os.getenv("DB_USER", "taskuser")
DB_PASSWORD = os.getenv("DB_PASSWORD", "taskpassword")


def get_connection():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        cursor_factory=RealDictCursor,
    )


def initialize_database() -> None:
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS tasks (
        id SERIAL PRIMARY KEY,
        title TEXT NOT NULL,
        created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """

    last_error = None

    # A short retry loop prevents the backend from failing immediately
    # when PostgreSQL is still starting inside Docker Compose or Kubernetes.
    for _ in range(10):
        try:
            with closing(get_connection()) as connection:
                with connection, connection.cursor() as cursor:
                    cursor.execute(create_table_sql)
            return
        except psycopg2.Error as error:
            last_error = error
            time.sleep(3)

    if last_error is not None:
        raise last_error


def check_database_connection() -> bool:
    try:
        with closing(get_connection()) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1;")
                cursor.fetchone()
        return True
    except psycopg2.Error:
        return False


def fetch_tasks() -> list[dict]:
    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id, title, created_at FROM tasks ORDER BY created_at DESC, id DESC;"
            )
            return cursor.fetchall()


def create_task(title: str) -> dict:
    with closing(get_connection()) as connection:
        with connection, connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO tasks (title) VALUES (%s) RETURNING id, title, created_at;",
                (title,),
            )
            return cursor.fetchone()


def delete_task(task_id: int) -> bool:
    with closing(get_connection()) as connection:
        with connection, connection.cursor() as cursor:
            cursor.execute("DELETE FROM tasks WHERE id = %s RETURNING id;", (task_id,))
            return cursor.fetchone() is not None
