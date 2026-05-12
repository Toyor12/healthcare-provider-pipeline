"""
Extract healthcare provider data from the CMS NPI Registry API.
Fetches providers by taxonomy (specialty) and state, handling
pagination, retries, and rate limiting robustly.
"""
import httpx
import json
import time
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_URL = "https://npiregistry.cms.hhs.gov/api/"
RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

TAXONOMIES = [
    {"code": "207Q00000X", "label": "family_medicine"},
    {"code": "207R00000X", "label": "internal_medicine"},
    {"code": "2084P0800X", "label": "psychiatry"},
    {"code": "207X00000X", "label": "orthopaedic_surgery"},
]

STATES = ["NY", "CA", "TX", "FL", "IL"]


def fetch_providers(
    taxonomy_code: str,
    state: str,
    limit: int = 200,
    max_retries: int = 3,
) -> list[dict]:
    """Fetch providers from CMS NPI API for a given taxonomy and state."""
    params = {
        "version": "2.1",
        "taxonomy_description": taxonomy_code,
        "state": state,
        "limit": limit,
        "skip": 0,
    }
    all_results = []
    while True:
        for attempt in range(max_retries):
            try:
                response = httpx.get(
                    BASE_URL,
                    params=params,
                    timeout=30.0,
                )
                response.raise_for_status()
                data = response.json()
                results = data.get("results", [])
                all_results.extend(results)
                logger.info(
                    f"Fetched {len(results)} providers | "
                    f"taxonomy={taxonomy_code} state={state} "
                    f"skip={params['skip']}"
                )
                if len(results) < limit:
                    return all_results
                params["skip"] += limit
                time.sleep(0.5)
                break
            except httpx.HTTPStatusError as e:
                logger.warning(f"HTTP error attempt {attempt+1}: {e}")
                time.sleep(2 ** attempt)
            except httpx.RequestError as e:
                logger.warning(f"Request error attempt {attempt+1}: {e}")
                time.sleep(2 ** attempt)
        else:
            logger.error(
                f"Failed after {max_retries} retries | "
                f"taxonomy={taxonomy_code} state={state}"
            )
            return all_results


def run_extraction() -> Path:
    """Run full extraction across all taxonomies and states."""
    all_providers = []
    for taxonomy in TAXONOMIES:
        for state in STATES:
            providers = fetch_providers(
                taxonomy_code=taxonomy["code"],
                state=state,
            )
            for p in providers:
                p["_taxonomy_label"] = taxonomy["label"]
                p["_state_queried"] = state
            all_providers.extend(providers)
            time.sleep(1)

    output_path = RAW_DIR / "providers_raw.json"
    with open(output_path, "w") as f:
        json.dump(all_providers, f, indent=2)

    logger.info(f"Extraction complete. {len(all_providers)} records saved to {output_path}")
    return output_path


if __name__ == "__main__":
    run_extraction()
