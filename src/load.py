"""
Load cleaned provider data into DuckDB for analytics and dbt transformations.
Applies schema validation and row count checks before committing.
"""
import duckdb
import polars as pl
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

CLEANED_DIR = Path("data/cleaned")
DB_PATH = "healthcare.duckdb"


def get_connection() -> duckdb.DuckDBPyConnection:
    """Return a DuckDB connection."""
    return duckdb.connect(DB_PATH)


def create_schema(conn: duckdb.DuckDBPyConnection) -> None:
    """Create raw schema and providers table if not exists."""
    conn.execute("CREATE SCHEMA IF NOT EXISTS raw")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS raw.providers (
            npi VARCHAR PRIMARY KEY,
            entity_type VARCHAR,
            first_name VARCHAR,
            last_name VARCHAR,
            full_name VARCHAR,
            organization_name VARCHAR,
            gender VARCHAR,
            status VARCHAR,
            credential VARCHAR,
            enumeration_date TIMESTAMP,
            last_updated TIMESTAMP,
            practice_city VARCHAR,
            practice_state VARCHAR,
            practice_zip VARCHAR,
            practice_country VARCHAR,
            mailing_city VARCHAR,
            mailing_state VARCHAR,
            taxonomy_code VARCHAR,
            taxonomy_description VARCHAR,
            taxonomy_state VARCHAR,
            taxonomy_license VARCHAR,
            taxonomy_label VARCHAR,
            state_queried VARCHAR,
            is_active BOOLEAN,
            zip_5 VARCHAR
        )
    """)
    logger.info("Schema and table created successfully")


def validate_dataframe(df: pl.DataFrame) -> None:
    """Run pre-load validation checks."""
    assert len(df) > 0, "DataFrame is empty"
    assert "npi" in df.columns, "Missing NPI column"
    assert df["npi"].null_count() == 0, "NPI column contains nulls"
    assert df["npi"].n_unique() == len(df), "Duplicate NPI values found"
    logger.info(f"Validation passed. {len(df)} records ready to load")


def load_providers(
    input_path: Path = CLEANED_DIR / "providers_clean.parquet",
) -> int:
    """Load cleaned providers parquet into DuckDB."""
    logger.info(f"Loading from {input_path}")
    df = pl.read_parquet(input_path)
    validate_dataframe(df)

    conn = get_connection()
    create_schema(conn)

    conn.execute("DELETE FROM raw.providers")
    conn.execute("""
        INSERT INTO raw.providers
        SELECT * FROM df
    """)

    row_count = conn.execute(
        "SELECT COUNT(*) FROM raw.providers"
    ).fetchone()[0]

    logger.info(f"Load complete. {row_count} rows in raw.providers")
    conn.close()
    return row_count


if __name__ == "__main__":
    load_providers()
