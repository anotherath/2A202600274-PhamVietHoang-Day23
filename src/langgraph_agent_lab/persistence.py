"""Checkpointer adapter."""

from __future__ import annotations

from typing import Any


def build_checkpointer(
    kind: str = "memory", database_url: str | None = None
) -> Any | None:  # type: ignore[valid-type]  # noqa: ANN401
    """Return a LangGraph checkpointer.

    Supported:
    - "none": no persistence (returns None)
    - "memory": in-memory storage (MemorySaver)
    - "sqlite": SQLite database with WAL mode
    - "postgres": PostgreSQL database

    For SQLite, database_url should be a file path like "checkpoints.db".
    For Postgres, use a connection string like "postgresql://user:pass@host/db".
    """
    if kind == "none":
        return None
    if kind == "memory":
        from langgraph.checkpoint.memory import MemorySaver

        return MemorySaver()
    if kind == "sqlite":
        try:
            import sqlite3  # noqa: I001
            from langgraph.checkpoint.sqlite import SqliteSaver  # type: ignore[import-not-found]
        except ImportError as exc:
            raise RuntimeError(
                "SQLite checkpointer requires: pip install langgraph-checkpoint-sqlite"
            ) from exc
        # Correct API for langgraph-checkpoint-sqlite: use conn parameter with sqlite3.connect
        conn = sqlite3.connect(database_url or "checkpoints.db")
        # Enable WAL mode for better concurrency
        conn.execute("PRAGMA journal_mode=WAL")
        return SqliteSaver(conn=conn)
    if kind == "postgres":
        try:
            from langgraph.checkpoint.postgres import (  # type: ignore[import-not-found]
                PostgresSaver,
            )
        except ImportError as exc:
            raise RuntimeError(
                "Postgres checkpointer requires: pip install langgraph-checkpoint-postgres"
            ) from exc
        return PostgresSaver.from_conn_string(database_url or "")
    raise ValueError(f"Unknown checkpointer kind: {kind}")
