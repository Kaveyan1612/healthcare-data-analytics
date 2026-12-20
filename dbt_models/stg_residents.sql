-- dbt staging model: standardize resident stay types & derive stay_status + los_days
SELECT
    resident_id,
    facility_id,
    CAST(age AS INTEGER) AS age,
    gender,
    TRIM(care_level) AS care_level,
    TRIM(primary_payer) AS primary_payer,
    ROUND(acuity_score, 2) AS acuity_score,
    ROUND(daily_rate_usd, 2) AS daily_rate_usd,
    DATE(admit_date) AS admit_date,
    DATE(discharge_date) AS discharge_date,
    CASE WHEN discharge_date IS NULL THEN 'Active' ELSE 'Discharged' END AS stay_status,
    CAST(
        julianday(COALESCE(discharge_date, '2025-12-31')) - julianday(admit_date)
        AS INTEGER
    ) AS length_of_stay_days
FROM {{ source('senior_living_ops', 'dim_residents') }}
WHERE age BETWEEN 55 AND 115
  AND (discharge_date IS NULL OR discharge_date >= admit_date)
