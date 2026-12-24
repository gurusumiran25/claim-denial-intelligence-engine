"""End-to-end dbt build against a tiny synthetic DuckDB warehouse."""

from __future__ import annotations

from pathlib import Path

import pytest


def test_dbt_builds_features_and_runs_data_tests_on_synthetic_sources(
    tmp_path: Path,
) -> None:
    duckdb = pytest.importorskip("duckdb")
    from scripts.run_local_duckdb import build_features, load_sources

    parquet_dir = tmp_path / "parquet"
    parquet_dir.mkdir()
    connection = duckdb.connect()
    try:
        connection.execute(
            """
            create table claims_unified (
                claim_id varchar, claim_type varchar, bene_id varchar,
                provider_id varchar, rendering_npi varchar, from_dt date,
                thru_dt date, primary_dx varchar, procedure_code varchar,
                drg_code varchar, los_days integer, n_lines integer,
                amount double, age_at_claim integer, sex integer,
                coverage_active boolean
            )
            """
        )
        connection.executemany(
            "insert into claims_unified values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    "A0000001",
                    "outpatient",
                    "B1",
                    "P1",
                    "111",
                    "2008-06-01",
                    "2008-06-01",
                    "250",
                    "99213",
                    None,
                    None,
                    1,
                    120.0,
                    70,
                    1,
                    True,
                ),
                (
                    "A0000002",
                    "outpatient",
                    "B1",
                    "P1",
                    "111",
                    "2008-11-01",
                    "2008-11-01",
                    "401",
                    "99214",
                    None,
                    None,
                    1,
                    180.0,
                    70,
                    1,
                    True,
                ),
                (
                    "C0007777",
                    "outpatient",
                    "B1",
                    "P1",
                    "111",
                    "2009-01-01",
                    "2009-01-01",
                    "250",
                    "99213",
                    None,
                    None,
                    2,
                    240.0,
                    71,
                    1,
                    True,
                ),
                (
                    "A0000004",
                    "carrier",
                    "B1",
                    "P1",
                    "111",
                    "2010-08-01",
                    "2010-08-01",
                    "414",
                    "UNKNOWN",
                    None,
                    None,
                    1,
                    90.0,
                    72,
                    1,
                    True,
                ),
            ],
        )
        connection.execute(
            """
            create table claim_labels (
                claim_id varchar, days_to_file integer, auth_required boolean,
                auth_on_file boolean, is_denied integer, carc_code varchar
            )
            """
        )
        connection.executemany(
            "insert into claim_labels values (?, ?, ?, ?, ?, ?)",
            [
                ("A0000001", 10, False, True, 0, "CO-16"),
                ("A0000002", 15, True, False, 1, "CO-197"),
                ("C0007777", 12, True, True, 0, "CO-16"),
                ("A0000004", 8, False, True, 0, "CO-16"),
            ],
        )
        flags = [
            "sp_alzheimer",
            "sp_chf",
            "sp_kidney",
            "sp_cancer",
            "sp_copd",
            "sp_depression",
            "sp_diabetes",
            "sp_ischemic_heart",
            "sp_osteoporosis",
            "sp_ra_oa",
            "sp_stroke",
        ]
        flag_columns = ", ".join(f"{name} integer" for name in flags)
        connection.execute(
            f"""
            create table bene_year (
                bene_id varchar, year integer, birth_dt date, death_dt date,
                sex integer, hi_mons integer, smi_mons integer, {flag_columns}
            )
            """
        )
        flag_values = [1, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2]
        placeholders = ", ".join("?" for _ in range(7 + len(flags)))
        connection.execute(
            f"insert into bene_year values ({placeholders})",
            ["B1", 2008, "1938-01-01", None, 1, 12, 12, *flag_values],
        )
        for table in ("claims_unified", "claim_labels", "bene_year"):
            destination = str(parquet_dir / f"{table}.parquet").replace("'", "''")
            connection.execute(f"copy {table} to '{destination}' (format parquet)")
    finally:
        connection.close()

    db_path = tmp_path / "warehouse" / "synthetic.duckdb"
    counts = load_sources(parquet_dir, db_path)
    assert counts == {"claims_unified": 4, "claim_labels": 4, "bene_year": 1}

    build_features(db_path)

    connection = duckdb.connect(str(db_path), read_only=True)
    try:
        features = connection.execute(
            """
            select provider_prior_claims, provider_prior_denied,
                   member_claims_prior_90d, chronic_count_prior_year, split
            from main.fct_claim_features
            where claim_id = 'C0007777'
            """
        ).fetchone()
        assert features == (1, 1, 1, 2, "train")
        assert connection.execute("select count(*) from main.fct_claim_features").fetchone()[0] == 4
        assert connection.execute("select count(*) from main.fct_denied_claims").fetchone()[0] == 1
    finally:
        connection.close()
