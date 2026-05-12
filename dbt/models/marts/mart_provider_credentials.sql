-- Mart: credential distribution by specialty
WITH base AS (
    SELECT * FROM {{ ref('stg_providers') }}
)
SELECT
    specialty,
    UPPER(TRIM(credential)) AS credential,
    COUNT(*) AS provider_count,
    ROUND(
        100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY specialty),
        2
    ) AS pct_of_specialty
FROM base
WHERE credential IS NOT NULL AND credential != ''
GROUP BY specialty, credential
ORDER BY specialty, provider_count DESC
