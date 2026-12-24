"""Run the existing dbt feature models locally on DuckDB (ADR-014).

From the repository root:
    pip install -r requirements-duckdb.txt
    python -m scripts.run_local_duckdb

The input Parquet files are exported from the local processed claims and beneficiary CSVs.
No BigQuery project, credentials, or network warehouse is required.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PARQUET_DIR = ROOT / "data" / "local" / "parquet"
DEFAULT_DB_PATH = ROOT / "data" / "local" / "claims.duckdb"
TABLES = ("claims_unified", "claim_labels", "bene_year")
PROFILE_DIR = ROOT / "dbt_project" / "profiles_duckdb"


def export_inputs(parquet_dir: Path) -> None:
    """Create the three dbt source Parquet files from the processed/raw project data."""
    subprocess.run(
        [
            sys.executable,
            "-m",
            "ingestion.export_for_bigquery",
            "--out",
            str(parquet_dir),
        ],
        cwd=ROOT,
        check=True,
    )


def load_sources(parquet_dir: Path, db_path: Path) -> dict[str, int]:
    """Load Parquet files into DuckDB source tables in the claims_dw schema."""
    missing = [name for name in TABLES if not (parquet_dir / f"{name}.parquet").is_file()]
    if missing:
        names = ", ".join(f"{name}.parquet" for name in missing)
        raise FileNotFoundError(
            f"Missing {names} in {parquet_dir}. Run without --skip-export and ensure "
            "data/processed plus data/raw/desynpuf are populated."
        )

    db_path.parent.mkdir(parents=True, exist_ok=True)
    counts: dict[str, int] = {}
    connection = duckdb.connect(str(db_path))
    try:
        connection.execute("create schema if not exists claims_dw")
        for name in TABLES:
            source = (parquet_dir / f"{name}.parquet").resolve()
            escaped = str(source).replace("'", "''")
            connection.execute(
                f"create or replace table claims_dw.{name} as "
                f"select * from read_parquet('{escaped}')"
            )
            counts[name] = connection.execute(
                f"select count(*) from claims_dw.{name}"
            ).fetchone()[0]
    finally:
        connection.close()
    return counts


def build_features(db_path: Path) -> None:
    """Execute the same dbt models and data tests against the DuckDB target."""
    command = [
        "dbt",
        "build",
        "--project-dir",
        str(ROOT / "dbt_project"),
        "--profiles-dir",
        str(PROFILE_DIR),
        "--target",
        "duckdb",
    ]
    env = os.environ.copy()
    env["CLAIM_DENIAL_DUCKDB_PATH"] = str(db_path.resolve())
    subprocess.run(command, cwd=ROOT, env=env, check=True)


def report_results(db_path: Path) -> None:
    """Print the resulting feature count and chronological split sizes."""
    connection = duckdb.connect(str(db_path), read_only=True)
    try:
        count = connection.execute(
            "select count(*) from main.fct_claim_features"
        ).fetchone()[0]
        splits = connection.execute(
            "select split, count(*) from main.fct_claim_features "
            "group by split order by split"
        ).fetchall()
    finally:
        connection.close()

    print(f"Built main.fct_claim_features: {count:,} rows")
    print("Split counts:")
    for split, rows in splits:
        print(f"  {split}: {rows:,}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parquet-dir", type=Path, default=DEFAULT_PARQUET_DIR)
    parser.add_argument("--db-path", type=Path, default=DEFAULT_DB_PATH)
    parser.add_argument(
        "--skip-export",
        action="store_true",
        help="Reuse Parquet files already present in --parquet-dir.",
    )
    args = parser.parse_args()

    if not args.skip_export:
        export_inputs(args.parquet_dir)
    counts = load_sources(args.parquet_dir, args.db_path)
    print("Loaded DuckDB source tables:")
    for name, count in counts.items():
        print(f"  claims_dw.{name}: {count:,} rows")

    build_features(args.db_path)
    report_results(args.db_path)


if __name__ == "__main__":
    main()
