-- ============================================================================
-- Healthcare & Senior Living Operations SQL Analytics Suite
-- Target Warehouse: data/senior_living_ops.db (Star Schema: 2 Dims, 2 Facts)
-- ============================================================================

-- Q1: Executive Facility Occupancy, RevPOR (Revenue per Occupied Bed-Day) & Denial Rate (2025 FY)
WITH annual_ops AS (
    SELECT
        facility_id,
        SUM(available_bed_days) AS avail_bed_days,
        SUM(occupied_bed_days) AS occ_bed_days,
        ROUND(SUM(gross_revenue_usd), 2) AS annual_revenue_usd,
        ROUND(AVG(nursing_hours_per_resident_day), 2) AS avg_nhppd,
        ROUND(AVG(claim_denial_rate_pct), 2) AS avg_denial_pct
    FROM fact_monthly_operations
    GROUP BY facility_id
),
active_census AS (
    SELECT facility_id, COUNT(*) AS active_residents
    FROM dim_residents
    WHERE discharge_date IS NULL
    GROUP BY facility_id
)
SELECT
    f.facility_id,
    f.facility_name,
    f.state,
    f.region,
    f.licensed_beds,
    COALESCE(ac.active_residents, 0) AS current_census,
    ROUND(100.0 * COALESCE(ac.active_residents, 0) / f.licensed_beds, 1) AS point_in_time_occ_pct,
    ROUND(100.0 * ao.occ_bed_days / ao.avail_bed_days, 1) AS fy25_bed_day_occ_pct,
    ROUND(ao.annual_revenue_usd / NULLIF(ao.occ_bed_days, 0), 2) AS rev_per_occupied_day_usd,
    ao.annual_revenue_usd,
    ao.avg_nhppd,
    ao.avg_denial_pct
FROM dim_facilities f
JOIN annual_ops ao USING (facility_id)
LEFT JOIN active_census ac USING (facility_id)
ORDER BY fy25_bed_day_occ_pct DESC;

-- Q2: Clinical Safety Incident Rate per 1,000 Occupied Resident-Days & Hospital Transfer %
WITH fac_bed_days AS (
    SELECT facility_id, SUM(occupied_bed_days) AS occ_bed_days
    FROM fact_monthly_operations
    GROUP BY facility_id
),
fac_incidents AS (
    SELECT
        facility_id,
        COUNT(*) AS total_incidents,
        SUM(CASE WHEN severity = 'High' THEN 1 ELSE 0 END) AS high_sev_incidents,
        SUM(hospital_transfer_flag) AS hospital_transfers,
        ROUND(AVG(resolution_hours), 1) AS avg_resolution_hrs
    FROM fact_clinical_incidents
    GROUP BY facility_id
)
SELECT
    f.facility_name,
    f.state,
    fi.total_incidents,
    fi.high_sev_incidents,
    ROUND(1000.0 * fi.total_incidents / bd.occ_bed_days, 2) AS incidents_per_1000_bed_days,
    ROUND(100.0 * fi.hospital_transfers / fi.total_incidents, 1) AS hospital_transfer_rate_pct,
    fi.avg_resolution_hrs
FROM dim_facilities f
JOIN fac_bed_days bd USING (facility_id)
JOIN fac_incidents fi USING (facility_id)
ORDER BY incidents_per_1000_bed_days DESC;

-- Q3: Monthly Clinical Incident Trend, Running YTD Total & MoM % Change (Window Functions)
WITH monthly_inc AS (
    SELECT
        substr(incident_date, 1, 7) AS year_month,
        COUNT(*) AS incidents,
        SUM(CASE WHEN severity = 'High' THEN 1 ELSE 0 END) AS high_severity,
        SUM(hospital_transfer_flag) AS transfers
    FROM fact_clinical_incidents
    GROUP BY 1
)
SELECT
    year_month,
    incidents,
    high_severity,
    transfers,
    SUM(incidents) OVER (ORDER BY year_month) AS ytd_running_incidents,
    incidents - LAG(incidents) OVER (ORDER BY year_month) AS mom_delta,
    ROUND(
        100.0 * (incidents - LAG(incidents) OVER (ORDER BY year_month))
        / NULLIF(LAG(incidents) OVER (ORDER BY year_month), 0),
        1
    ) AS mom_change_pct
FROM monthly_inc
ORDER BY year_month;

-- Q4: Regional Benchmarking — Rank Facilities by High-Severity Incidents Within Region
SELECT *
FROM (
    SELECT
        f.region,
        f.facility_name,
        f.state,
        COUNT(*) AS high_sev_count,
        DENSE_RANK() OVER (PARTITION BY f.region ORDER BY COUNT(*) DESC) AS regional_risk_rank
    FROM fact_clinical_incidents i
    JOIN dim_facilities f USING (facility_id)
    WHERE i.severity = 'High'
    GROUP BY f.region, f.facility_name, f.state
) ranked
WHERE regional_risk_rank <= 2
ORDER BY region, regional_risk_rank;

-- Q5: Care-Level & Payer-Mix Cohort Analysis (Length of Stay, Acuity & Daily Rate)
SELECT
    care_level,
    primary_payer,
    COUNT(*) AS resident_stays,
    ROUND(AVG(acuity_score), 2) AS avg_acuity,
    ROUND(AVG(daily_rate_usd), 2) AS avg_daily_rate_usd,
    ROUND(
        AVG(
            CASE
                WHEN discharge_date IS NOT NULL
                THEN julianday(discharge_date) - julianday(admit_date)
            END
        ),
        1
    ) AS avg_discharged_los_days
FROM dim_residents
GROUP BY care_level, primary_payer
ORDER BY care_level, resident_stays DESC;

-- Q6: Shift-Window & Incident-Type Operational Troubleshooting Matrix
SELECT
    incident_type,
    shift_window,
    COUNT(*) AS incident_count,
    SUM(CASE WHEN severity = 'High' THEN 1 ELSE 0 END) AS high_sev_count,
    ROUND(100.0 * SUM(hospital_transfer_flag) / COUNT(*), 1) AS transfer_pct,
    ROUND(AVG(resolution_hours), 1) AS avg_resolution_hrs
FROM fact_clinical_incidents
GROUP BY incident_type, shift_window
ORDER BY incident_type, incident_count DESC;
