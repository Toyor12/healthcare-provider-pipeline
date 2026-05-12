# Healthcare Provider Data Pipeline

End-to-end data pipeline ingesting, transforming, and analysing healthcare provider data from the CMS NPI Registry API. Built to demonstrate production-grade data engineering practices including robust data acquisition, multi-stage transformation, data quality validation, and analytics engineering with dbt.

## Architecture
CMS NPI Registry API
|
extract.py        -- httpx, pagination, retries, rate limiting
|
transform.py      -- Pandas cleaning + Polars transformations
|
load.py           -- DuckDB ingestion with schema validation
|
dbt models        -- staging views + analytics mart tables
## Key Features

- Fetches 4 provider specialties across 5 US states from the CMS NPI Registry
- Robust crawler with retry logic, rate limiting, and error handling
- Dual-framework transformation: Pandas for cleaning, Polars for performance
- DuckDB storage with schema validation and pre-load quality checks
- dbt staging and mart models with built-in data tests
- 23 pytest tests covering extraction, transformation, and load validation
- GitHub Actions CI/CD pipeline running on every push

## Tech Stack

| Layer | Tools |
|---|---|
| Data Acquisition | Python, httpx |
| Transformation | Pandas, Polars |
| Storage | DuckDB |
| Analytics Engineering | dbt-duckdb |
| Testing | pytest, pytest-cov |
| CI/CD | GitHub Actions |

## Project Structure
healthcare-provider-pipeline/
├── src/
│   ├── extract.py          # CMS NPI API crawler
│   ├── transform.py        # Pandas + Polars transformation
│   ├── load.py             # DuckDB loader with validation
│   └── pipeline.py         # Orchestrator
├── tests/
│   ├── test_transform.py   # 16 transformation tests
│   └── test_load.py        # 7 load and validation tests
├── dbt/
│   ├── dbt_project.yml
│   ├── profiles.yml
│   └── models/
│       ├── staging/
│       │   └── stg_providers.sql
│       ├── marts/
│       │   ├── mart_providers_by_specialty.sql
│       │   └── mart_provider_credentials.sql
│       └── schema.yml
├── .github/
│   └── workflows/
│       └── ci.yml
├── requirements.txt
└── README.md
## Setup

```bash
git clone https://github.com/Toyor12/healthcare-provider-pipeline.git
cd healthcare-provider-pipeline
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install pyarrow
```

## Run the Pipeline

```bash
cd src
python pipeline.py
```

## Run Tests

```bash
python -m pytest tests/ -v --cov=src
```

## Data Source

CMS NPI Registry API — public domain US government data.
https://npiregistry.cms.hhs.gov/api/

## Author

Oyewole Oluwatoyosi — Data Engineer | Analytics Engineer
GitHub: github.com/Toyor12
LinkedIn: linkedin.com/in/oluwatoyosi-oyewole-3a75b2109
Portfolio: toyor12.github.io
