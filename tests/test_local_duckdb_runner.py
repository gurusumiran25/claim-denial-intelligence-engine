"""Integration tests for loading the local DuckDB source tables."""

from __future__ import annotations

from pathlib import Path

import pytest


def _runner():
    pytest.importorskip("duckdb")
    from scripts.run_local_duckdb import TABLES, load_sources

    return TABLES, load_sources


def test_load_sources_creates_schema_tables_and_returns_row_counts(tmp_path: Path) -> None:
    duckdb = pytest.importorskip("duckdb")
    tables_to_load, load_sources = _runner()
    parquet_dir = tmp_path / "parquet"
    parquet_dir.mkdir()

    connection = duckdb.connect()
    try:
        for index, name in enumerate(tables_to_load, start=1):
            source = parquet_dir / f"{name}.parquet"
            escaped = str(source).replace("'", "''")
            connection.execute(
                f"copy (select * from range({index})) to '{escaped}' (format parquet)"
            )
    finally:
        connection.close()

    db_path = tmp_path / "warehouse" / "claims.duckdb"
    counts = load_sources(parquet_dir, db_path)

    assert counts == dict(zip(tables_to_load, (1, 2, 3), strict=True))

    connection = duckdb.connect(str(db_path), read_only=True)
    try:
        tables = connection.execute(
            "select table_name from information_schema.tables "
            "where table_schema = 'claims_dw' order by table_name"
        ).fetchall()
        assert tables == [(name,) for name in sorted(tables_to_load)]
        assert connection.execute(
            "select * from claims_dw.claim_labels order by range"
        ).fetchall() == [(0,), (1,)]
    finally:
        connection.close()


def test_load_sources_reports_missing_parquet_files(tmp_path: Path) -> None:
    _, load_sources = _runner()
    with pytest.raises(FileNotFoundError, match="claims_unified.parquet"):
        load_sources(tmp_path, tmp_path / "claims.duckdb")
