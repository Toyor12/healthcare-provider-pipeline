"""Tests for the transform module."""
import pytest
import pandas as pd
import polars as pl
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from transform import (
    extract_address,
    extract_taxonomy,
    flatten_provider,
    clean_with_pandas,
    transform_with_polars,
)

SAMPLE_RECORD = {
    "number": "1234567890",
    "enumeration_type": "NPI-1",
    "_taxonomy_label": "family_medicine",
    "_state_queried": "NY",
    "basic": {
        "first_name": "john",
        "last_name": "doe",
        "gender": "M",
        "status": "A",
        "credential": "MD",
        "enumeration_date": "2010-01-15",
        "last_updated": "2023-06-01",
    },
    "addresses": [
        {
            "address_purpose": "LOCATION",
            "city": "New York",
            "state": "NY",
            "postal_code": "10001",
            "country_name": "United States",
        },
        {
            "address_purpose": "MAILING",
            "city": "Brooklyn",
            "state": "NY",
            "postal_code": "11201",
            "country_name": "United States",
        },
    ],
    "taxonomies": [
        {
            "code": "207Q00000X",
            "desc": "Family Medicine",
            "state": "NY",
            "license": "NY12345",
            "primary": True,
        }
    ],
}

SAMPLE_RECORD_2 = {
    "number": "9999999999",
    "enumeration_type": "NPI-1",
    "_taxonomy_label": "psychiatry",
    "_state_queried": "CA",
    "basic": {
        "first_name": "jane",
        "last_name": "smith",
        "gender": "F",
        "status": "A",
        "credential": "MD",
        "enumeration_date": "2012-03-20",
        "last_updated": "2024-01-01",
    },
    "addresses": [
        {
            "address_purpose": "LOCATION",
            "city": "Los Angeles",
            "state": "CA",
            "postal_code": "90001",
            "country_name": "United States",
        }
    ],
    "taxonomies": [
        {
            "code": "2084P0800X",
            "desc": "Psychiatry",
            "state": "CA",
            "license": "CA99999",
            "primary": True,
        }
    ],
}


def make_df(records: list) -> pd.DataFrame:
    """Build a DataFrame from flattened provider records."""
    rows = [flatten_provider(r) for r in records]
    return pd.DataFrame(rows)


def test_extract_address_returns_correct_purpose():
    addr = extract_address(SAMPLE_RECORD["addresses"], "LOCATION")
    assert addr["city"] == "New York"


def test_extract_address_returns_empty_for_missing():
    addr = extract_address(SAMPLE_RECORD["addresses"], "BILLING")
    assert addr == {}


def test_extract_taxonomy_returns_primary():
    tax = extract_taxonomy(SAMPLE_RECORD["taxonomies"])
    assert tax["code"] == "207Q00000X"


def test_extract_taxonomy_returns_empty_for_none():
    tax = extract_taxonomy([])
    assert tax == {}


def test_flatten_provider_returns_npi():
    flat = flatten_provider(SAMPLE_RECORD)
    assert flat["npi"] == "1234567890"


def test_flatten_provider_returns_practice_city():
    flat = flatten_provider(SAMPLE_RECORD)
    assert flat["practice_city"] == "New York"


def test_flatten_provider_returns_taxonomy_label():
    flat = flatten_provider(SAMPLE_RECORD)
    assert flat["taxonomy_label"] == "family_medicine"


def test_clean_with_pandas_deduplicates():
    df = make_df([SAMPLE_RECORD, SAMPLE_RECORD])
    cleaned = clean_with_pandas(df)
    assert len(cleaned) == 1


def test_clean_with_pandas_sets_is_active():
    df = make_df([SAMPLE_RECORD])
    cleaned = clean_with_pandas(df)
    assert cleaned["is_active"].iloc[0] == True


def test_clean_with_pandas_maps_gender():
    df = make_df([SAMPLE_RECORD])
    cleaned = clean_with_pandas(df)
    assert cleaned["gender"].iloc[0] == "Male"


def test_clean_with_pandas_maps_female_gender():
    df = make_df([SAMPLE_RECORD_2])
    cleaned = clean_with_pandas(df)
    assert cleaned["gender"].iloc[0] == "Female"


def test_clean_with_pandas_truncates_zip():
    df = make_df([SAMPLE_RECORD])
    cleaned = clean_with_pandas(df)
    assert len(cleaned["practice_zip"].iloc[0]) <= 5


def test_clean_with_pandas_multiple_records():
    df = make_df([SAMPLE_RECORD, SAMPLE_RECORD_2])
    cleaned = clean_with_pandas(df)
    assert len(cleaned) == 2


def test_transform_with_polars_adds_full_name():
    df = make_df([SAMPLE_RECORD])
    cleaned = clean_with_pandas(df)
    pl_df = transform_with_polars(cleaned)
    assert "full_name" in pl_df.columns


def test_transform_with_polars_returns_polars_dataframe():
    df = make_df([SAMPLE_RECORD])
    cleaned = clean_with_pandas(df)
    pl_df = transform_with_polars(cleaned)
    assert isinstance(pl_df, pl.DataFrame)


def test_transform_with_polars_no_null_npi():
    df = make_df([SAMPLE_RECORD, SAMPLE_RECORD_2])
    cleaned = clean_with_pandas(df)
    pl_df = transform_with_polars(cleaned)
    assert pl_df["npi"].null_count() == 0
