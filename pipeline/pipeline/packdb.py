"""Membuat file paket .sqlite kosong sesuai schema.sql."""

from __future__ import annotations

import sqlite3
from importlib import resources
from pathlib import Path

from . import SCHEMA_VERSION


def schema_sql() -> str:
    return resources.files(__package__).joinpath("schema.sql").read_text(encoding="utf-8")


def create_pack(path: Path | str, meta: dict[str, str] | None = None) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.executescript(schema_sql())
    rows = {"schema_version": str(SCHEMA_VERSION), **(meta or {})}
    conn.executemany("INSERT OR REPLACE INTO meta(key, value) VALUES (?, ?)", rows.items())
    conn.commit()
    return conn
