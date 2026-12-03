"""Lightweight checks that the committed schema and package import cleanly.

These do not download data and do not claim any research results.
"""

import sqlite3
from pathlib import Path

from alpha_pipeline.ingest import apply_schema, default_schema_path


def test_schema_file_exists() -> None:
    path = default_schema_path()
    assert path.is_file()
    text = path.read_text(encoding="utf-8")
    assert "CREATE TABLE IF NOT EXISTS prices" in text
    assert "PRIMARY KEY (ticker, date)" in text


def test_schema_applies_to_in_memory_db() -> None:
    conn = sqlite3.connect(":memory:")
    try:
        apply_schema(conn, default_schema_path())
        names = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }
        assert "prices" in names
        assert "ingest_runs" in names
        columns = {
            row[1] for row in conn.execute("PRAGMA table_info(prices)")
        }
        assert {"ticker", "date", "open", "high", "low", "close", "adj_close", "volume"} <= columns
    finally:
        conn.close()


def test_repo_does_not_ship_a_database() -> None:
    root = Path(__file__).resolve().parents[1]
    shipped = list(root.glob("*.db")) + list(root.glob("data/*.db"))
    # data/ is gitignored; this only fails if a database is accidentally committed
    # next to the source or left as a tracked example file in the tree we test.
    tracked_like = [p for p in shipped if p.exists()]
    # A local test run may create data/prices.db — that is fine as long as it
    # is under data/, which gitignore covers. We only flag databases elsewhere.
    unexpected = [p for p in tracked_like if p.parent.name != "data"]
    assert unexpected == []
