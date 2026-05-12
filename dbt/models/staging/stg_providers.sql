-- Staging model: clean and rename raw provider fields
WITH source AS (
    SELECT * FROM raw.providers
),
staged AS (
    SELECT
        npi,
        entity_type,
        full_name,
        first_name,
        last_name,
        organization_name,
        gender,
        credential,
        enumeration_date,
        last_updated,
        practice_city,
        practice_state,
        practice_zip AS zip_code,
        practice_country,
        taxonomy_code,
        taxonomy_description,
        taxonomy_label AS specialty,
        state_queried,
        is_active,
        zip_5
    FROM source
    WHERE npi IS NOT NULL
)
SELECT * FROM staged
