"""Initialize an empty Karez schema, optionally importing a stopped SQLite event."""
import argparse
import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path

import psycopg
from psycopg import sql
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parents[1]
TABLES = ("state", "guests", "staff_sessions", "teams", "questions", "answers",
          "blessings", "prizes", "draws", "photos", "scores", "mosaics", "audit")


def copy_event(source, target):
    found = {r[0] for r in source.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
    if found != set(TABLES):
        raise ValueError("Source tables differ from the supported Karez schema.")
    if source.execute("SELECT COUNT(*) FROM state WHERE id=1").fetchone()[0] != 1:
        raise ValueError("Source has no event state.")
    for table in TABLES:
        rows = source.execute(f'SELECT * FROM "{table}"')
        columns = [col[0] for col in rows.description]
        insert = sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(
            sql.Identifier(table), sql.SQL(", ").join(map(sql.Identifier, columns)),
            sql.SQL(", ").join(sql.Placeholder() for _ in columns))
        count = 0
        with target.cursor() as cursor:
            while batch := rows.fetchmany(500):
                cursor.executemany(insert, batch)
                count += len(batch)
        name = sql.Identifier(table)
        total = target.execute(sql.SQL("SELECT count(*) FROM {}").format(name)).fetchone()[0]
        if total != count:
            raise ValueError(f"Row count mismatch for {table}")
        if "id" in columns and table != "state":
            target.execute(sql.SQL(
                "SELECT setval(pg_get_serial_sequence(%s,'id'), "
                "GREATEST(COALESCE(max(id),1),1), COALESCE(max(id),0)>=1) FROM {}"
            ).format(name), (f"karez.{table}",))
        print(f"{table}: {count}")


def initialize(url, source_path):
    with psycopg.connect(url, connect_timeout=10) as target:
        # CREATE SCHEMA refuses existing destinations. All DDL and rows commit together.
        target.execute((BASE / "migrations/001_event.sql").read_text(encoding="utf-8"))
        if source_path:
            uri = source_path.resolve(strict=True).as_uri() + "?mode=ro"
            with closing(sqlite3.connect(uri, uri=True)) as source:
                source.execute("BEGIN")
                copy_event(source, target)
        else:
            target.execute("INSERT INTO state(id) VALUES(1)")
            for q in json.loads((BASE / "content/questions.json").read_text(encoding="utf-8")):
                target.execute(
                    "INSERT INTO questions(kind,prompt,choices,correct,points,duration,round) "
                    "VALUES (%s,%s,%s,%s,%s,%s,%s)",
                    (q["kind"], q["prompt"], json.dumps(q["choices"]), q.get("correct"),
                     q.get("points", 100), q.get("duration", 20), q.get("round", "")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--sqlite", type=Path, help="Import all records from this SQLite database")
    mode.add_argument("--empty", action="store_true", help="Start a new event with the supplied questions")
    args = parser.parse_args()
    load_dotenv(BASE.parent / ".env", interpolate=False)
    if not os.getenv("DATABASE_URL"):
        parser.error("Set DATABASE_URL in the environment or project .env")
    initialize(os.environ["DATABASE_URL"], args.sqlite)
    print("Karez database committed.")
