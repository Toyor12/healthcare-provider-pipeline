-- Mart: provider counts and activity rates by specialty and state
WITH base AS (
    SELECT * FROM {{ ref('stg_providers') }}
)
SELECT
    specialty,
    practice_state,
    COUNT(*) AS total_providers,
    SUM(CASE WHEN is_active THEN 1 ELSE 0 END) AS active_providers,
    ROUND(
        100.0 * SUM(CASE WHEN is_active THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS active_rate_pct,
    COUNT(DISTINCT zip_code) AS unique_zip_codes
FROM base
GROUP BY specialty, practice_state
ORDER BY total_providers DESC
