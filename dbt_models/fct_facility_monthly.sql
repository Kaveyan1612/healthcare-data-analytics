-- dbt mart model: unified monthly facility executive scorecard (census + revenue + clinical safety)
WITH inc_monthly AS (
    SELECT
        facility_id,
        substr(incident_date, 1, 7) AS year_month,
        COUNT(*) AS total_incidents,
        SUM(CASE WHEN severity = 'High' THEN 1 ELSE 0 END) AS high_sev_incidents,
        SUM(hospital_transfer_flag) AS hospital_transfers
    FROM {{ source('senior_living_ops', 'fact_clinical_incidents') }}
    GROUP BY 1, 2
)
SELECT
    o.facility_id,
    f.facility_name,
    f.state,
    f.region,
    o.year_month,
    o.available_bed_days,
    o.occupied_bed_days,
    ROUND(100.0 * o.occupied_bed_days / o.available_bed_days, 2) AS occupancy_pct,
    o.gross_revenue_usd,
    ROUND(o.gross_revenue_usd / NULLIF(o.occupied_bed_days, 0), 2) AS revpor_usd,
    o.nursing_hours_per_resident_day,
    o.claim_denial_rate_pct,
    COALESCE(i.total_incidents, 0) AS total_incidents,
    COALESCE(i.high_sev_incidents, 0) AS high_sev_incidents,
    COALESCE(i.hospital_transfers, 0) AS hospital_transfers,
    ROUND(1000.0 * COALESCE(i.total_incidents, 0) / NULLIF(o.occupied_bed_days, 0), 2) AS incident_rate_per_1k_days
FROM {{ source('senior_living_ops', 'fact_monthly_operations') }} o
JOIN {{ source('senior_living_ops', 'dim_facilities') }} f USING (facility_id)
LEFT JOIN inc_monthly i
  ON i.facility_id = o.facility_id AND i.year_month = o.year_month
