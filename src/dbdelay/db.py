"""Build the DuckDB database from the monthly Parquet files."""
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[2]
SQL_DIR = ROOT / "sql"
DEFAULT_GLOB = str(ROOT / "data" / "raw" / "*.parquet")
DEFAULT_DB = ROOT / "data" / "db_delays.duckdb"


def load(parquet_glob: str = DEFAULT_GLOB, database: str | Path = DEFAULT_DB) -> duckdb.DuckDBPyConnection:
    """Run every file in sql/ in order and return the open connection."""
    con = duckdb.connect(str(database))
    for sql_file in sorted(SQL_DIR.glob("*.sql")):
        con.execute(sql_file.read_text().replace("{parquet_glob}", parquet_glob))
    return con


if __name__ == "__main__":
    con = load()
    n, late = con.execute("SELECT count(*), avg(is_late::INT) FROM features").fetchone()
    print(f"features: {n:,} rows, {late:.1%} late (6+ min)")
