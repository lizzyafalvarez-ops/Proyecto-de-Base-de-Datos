"""Small parameterized MySQL client."""

from collections.abc import Iterator
from contextlib import contextmanager
from urllib.parse import urlparse

try:
    import mysql.connector
except ImportError:  # pragma: no cover - connection is reported by the UI
    mysql = None


class MySQLClient:
    def __init__(self, url: str):
        self.url = url
        parsed = urlparse(url)
        self.config = {
            "host": parsed.hostname or "127.0.0.1",
            "port": parsed.port or 3306,
            "user": parsed.username or "aqualife_user",
            "password": parsed.password or "aqualife_pass",
            "database": (parsed.path or "/AquaLife").lstrip("/"),
            "charset": "utf8mb4",
        }

    @contextmanager
    def connection(self) -> Iterator[object]:
        if mysql is None:
            raise RuntimeError("Falta mysql-connector-python.")
        connection = mysql.connector.connect(**self.config)
        try:
            yield connection
        finally:
            connection.close()

    def fetch_all(self, sql: str, params: tuple = ()) -> list[dict]:
        with self.connection() as connection:
            cursor = connection.cursor(dictionary=True)
            try:
                cursor.execute(sql, params)
                return list(cursor.fetchall())
            finally:
                cursor.close()

    def call_procedure(self, name: str, params: tuple = ()) -> list[dict]:
        with self.connection() as connection:
            cursor = connection.cursor(dictionary=True)
            try:
                cursor.callproc(name, params)
                rows = []
                for result in cursor.stored_results():
                    rows.extend(result.fetchall())
                return rows
            finally:
                cursor.close()
