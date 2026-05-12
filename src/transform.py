"""
Transform raw CMS NPI provider data into a clean, structured format.
Uses Pandas for initial cleaning and Polars for final transformations,
applying validation and standardisation rules throughout.
"""
import json
import logging
import pandas as pd
import polars as pl
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

RAW_DIR = Path("data/raw")
CLEANED_DIR = Path("data/cleaned")
CLEANED_DIR.mkdir(parents=True, exist_ok=True)


def extract_address(addresses: list, address_purpose: str) -> dict:
    """Extract a specific address type from the addresses list."""
    for addr in addresses or []:
        if addr.get("address_purpose") == address_purpose:
            return addr
    return {}


def extract_taxonomy(taxonomies: list) -> dict:
    """Extract the primary taxonomy from the taxonomies list."""
    for tax in taxonomies or []:
        if tax.get("primary"):
            return tax
    return taxonomies[0] if taxonomies else {}


def flatten_provider(record: dict) -> dict:
    """Flatten a nested NPI provider record into a single row."""
    basic = record.get("basic", {})
    addresses = record.get("addresses", [])
    taxonomies = record.get("taxonomies", [])

    practice_addr = extract_address(addresses, "LOCATION")
    mailing_addr = extract_address(addresses, "MAILING")
    primary_taxonomy = extract_taxonomy(taxonomies)

    return {
        "npi": record.get("number"),
        "entity_type": record.get("enumeration_type"),
        "first_name": basic.get("first_name", ""),
        "last_name": basic.get("last_name", ""),
        "organization_name": basic.get("organization_name", ""),
        "gender": basic.get("gender", ""),
        "status": basic.get("status", ""),
        "credential": basic.get("credential", ""),
        "enumeration_date": basic.get("enumeration_date", ""),
        "last_updated": basic.get("last_updated", ""),
        "practice_city": practice_addr.get("city", ""),
        "practice_state": practice_addr.get("state", ""),
        "practice_zip": practice_addr.get("postal_code", ""),
        "practice_country": practice_addr.get("country_name", ""),
        "mailing_city": mailing_addr.get("city", ""),
        "mailing_state": mailing_addr.get("state", ""),
        "taxonomy_code": primary_taxonomy.get("code", ""),
        "taxonomy_description": primary_taxonomy.get("desc", ""),
        "taxonomy_state": primary_taxonomy.get("state", ""),
        "taxonomy_license": primary_taxonomy.get("license", ""),
        "taxonomy_label": record.get("_taxonomy_label", ""),
        "state_queried": record.get("_state_queried", ""),
    }


def clean_with_pandas(df: pd.DataFrame) -> pd.DataFrame:
    """Apply cleaning rules using Pandas."""
    df = df.copy()
    df = df.drop_duplicates(subset=["npi"])
    df["npi"] = df["npi"].astype(str).str.strip()
    df["first_name"] = df["first_name"].astype(str).str.strip().str.title()
    df["last_name"] = df["last_name"].astype(str).str.strip().str.title()
    df["organization_name"] = df["organization_name"].astype(str).str.strip().str.title()
    df["practice_state"] = df["practice_state"].astype(str).str.upper().str.strip()
    df["practice_zip"] = df["practice_zip"].astype(str).str[:5]
    df["gender"] = df["gender"].replace({"M": "Male", "F": "Female"})
    df["enumeration_date"] = df["enumeration_date"].astype(str)
    df["last_updated"] = df["last_updated"].astype(str)
    df["is_active"] = df["status"].astype(str).str.upper() == "A"
    logger.info(f"Pandas cleaning complete. Shape: {df.shape}")
    return df


def transform_with_polars(df: pd.DataFrame) -> pl.DataFrame:
    """Apply final transformations using Polars."""
    pdf = df.copy()
    for col in pdf.select_dtypes(include=["datetime64[ns]"]).columns:
        pdf[col] = pdf[col].astype(str)

    pl_df = pl.from_pandas(pdf)
    pl_df = pl_df.with_columns([
        pl.col("npi").cast(pl.Utf8),
        pl.col("taxonomy_label").str.replace("_", " ").str.to_titlecase(),
        (pl.col("first_name") + " " + pl.col("last_name")).alias("full_name"),
        pl.col("practice_zip").str.slice(0, 5).alias("zip_5"),
    ])
    pl_df = pl_df.filter(pl.col("npi").is_not_null())
    logger.info(f"Polars transformation complete. Shape: {pl_df.shape}")
    return pl_df


def run_transformation(
    input_path: Path = RAW_DIR / "providers_raw.json",
) -> Path:
    """Run full transformation pipeline."""
    logger.info(f"Loading raw data from {input_path}")
    with open(input_path) as f:
        raw = json.load(f)

    logger.info(f"Flattening {len(raw)} records")
    flattened = [flatten_provider(r) for r in raw]

    df = pd.DataFrame(flattened)
    df = clean_with_pandas(df)
    pl_df = transform_with_polars(df)

    output_path = CLEANED_DIR / "providers_clean.parquet"
    pl_df.write_parquet(output_path)
    logger.info(f"Saved {len(pl_df)} clean records to {output_path}")
    return output_path


if __name__ == "__main__":
    run_transformation()
