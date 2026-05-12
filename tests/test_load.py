"""Tests for the load module."""
import pytest
import polars as pl
import duckdb
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from load import get_connection, create_schema, validate_dataframe

TEST_DB = "test_healthcare.duckdb"


@pytest.fixture
def conn():
    c = duckdb.connect(TEST_DB)
    yield c
    c.close()
    Path(TEST_DB).unlink(missing_ok=True)


@pytest.fixture
def sample_df():
    return pl.DataFrame({
        "npi": ["1234567890", "9999999999"],
        "entity_type": ["NPI-1", "NPI-1"],
        "first_name": ["John", "Jane"],
        "last_name": ["Doe", "Smith"],
        "full_name": ["John Doe", "Jane Smith"],
        "organization_name": ["", ""],
        "gender": ["Male", "Female"],
        "status": ["A", "A"],
        "credential": ["MD", "MD"],
        "enumeration_date": ["2010-01-15", "2012-03-20"],
        "last_updated": ["2023-06-01", "2024-01-01"],
        "practice_city": ["New York", "Los Angeles"],
        "practice_state": ["NY", "CA"],
        "practice_zip": ["10001", "90001"],
        "practice_country": ["United States", "United States"],
        "mailing_city": ["Brooklyn", ""],
        "mailing_state": ["NY", ""],
        "taxonomy_code": ["207Q00000X", "2084P0800X"],
        "taxonomy_description": ["Family Medicine", "Psychiatry"],
        "taxonomy_state": ["NY", "CA"],
        "taxonomy_license": ["NY12345", "CA99999"],
        "taxonomy_label": ["Family Medicine", "Psychiatry"],
        "state_queried": ["NY", "CA"],
        "is_active": [True, True],
        "zip_5": ["10001", "90001"],
    })


def test_get_connection_returns_connection(conn):
    assert conn is not None


def test_create_schema_creates_raw_schema(conn):
    create_schema(conn)
    schemas = conn.execute(
        "SELECT schema_name FROM information_schema.schemata"
    ).fetchall()
    schema_names = [s[0] for s in schemas]
    assert "raw" in schema_names


def test_create_schema_creates_providers_table(conn):
    create_schema(conn)
    tables = conn.execute(
        "SELECT table_name FROM information_schema.tables "
        "WHERE table_schema = 'raw'"
    ).fetchall()
    table_names = [t[0] for t in tables]
    assert "providers" in table_names


def test_validate_dataframe_passes_valid_df(sample_df):
    validate_dataframe(sample_df)


def test_validate_dataframe_fails_on_empty():
    empty_df = pl.DataFrame({"npi": pl.Series([], dtype=pl.Utf8)})
    with pytest.raises(AssertionError):
        validate_dataframe(empty_df)


def test_validate_dataframe_fails_on_null_npi(sample_df):
    bad_df = sample_df.with_columns(
        pl.lit(None).cast(pl.Utf8).alias("npi")
    )
    with pytest.raises(AssertionError):
        validate_dataframe(bad_df)


def test_validate_dataframe_fails_on_duplicate_npi(sample_df):
    duped = pl.concat([sample_df, sample_df])
    with pytest.raises(AssertionError):
        validate_dataframe(duped)
