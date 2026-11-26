"""Load cleaned CSVs into SQLite star schema and execute sql/queries.sql."""

import re
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN_DIR = ROOT / "data" / "clean"
DB_PATH = ROOT / "data" / "social_media.db"
SCHEMA_PATH = ROOT / "sql" / "schema.sql"
QUERIES_PATH = ROOT / "sql" / "queries.sql"
RESULTS_DIR = ROOT / "reports" / "sql_results"


def parse_named_queries(sql_text: str) -> list[tuple[str, str]]:
    pattern = re.compile(r"--\s*QUERY\s+\d+:\s*([a-zA-Z0-9_]+)")
    matches = list(pattern.finditer(sql_text))
    queries = []
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(sql_text)
        stmt = sql_text[start:end].strip()
        if stmt:
            queries.append((m.group(1), stmt))
    return queries


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        for table in ["dim_creator", "dim_content_type", "dim_date", "fact_posts"]:
            pd.read_csv(CLEAN_DIR / f"{table}.csv").to_sql(table, conn, if_exists="append", index=False)
        for name, stmt in parse_named_queries(QUERIES_PATH.read_text(encoding="utf-8")):
            pd.read_sql_query(stmt, conn).to_csv(RESULTS_DIR / f"{name}.csv", index=False)
            print(f"Executed {name}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
