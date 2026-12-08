"""Bounded session pool for the event's private PostgreSQL schema."""
from contextlib import contextmanager

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool


class PostgresDatabase:
    def __init__(self, url):
        self.url = url

    def __enter__(self):
        self.pool = ConnectionPool(
            self.url, min_size=1, max_size=6, open=False,
            kwargs={"row_factory": dict_row, "prepare_threshold": None,
                    "connect_timeout": 10, "application_name": "karez"},
        )
        self.pool.open(wait=True)
        return self

    def __exit__(self, *exc):
        self.pool.close()

    @contextmanager
    def transaction(self, write=False):
        with self.pool.connection() as connection:
            connection.execute("SET LOCAL search_path TO karez")
            if write:
                # Serialize competing submissions and show-control changes.
                row = connection.execute("SELECT id FROM state WHERE id=1 FOR UPDATE").fetchone()
                if row is None:
                    raise RuntimeError("Karez event state is missing. Run the database initializer.")
            yield connection
