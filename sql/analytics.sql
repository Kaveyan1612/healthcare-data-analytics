-- 1. Occupancy rate per facility (join + aggregation)
SELECT f.name, f.state, f.licensed_beds,
       COUNT(r.resident_id) AS current_residents,
       ROUND(100.0*COUNT(r.resident_id)/f.licensed_beds,1) AS occupancy_pct
FROM facilities f
LEFT JOIN residents r ON r.facility_id=f.facility_id AND r.discharge_date IS NULL
GROUP BY f.facility_id ORDER BY occupancy_pct DESC;

-- 2. Incident rate per 100 residents by type and facility
WITH pop AS (SELECT facility_id, COUNT(*) AS n FROM residents GROUP BY facility_id)
SELECT f.name, i.incident_type, COUNT(*) AS incidents,
       ROUND(100.0*COUNT(*)/p.n,1) AS per_100_residents
FROM incidents i JOIN residents r USING(resident_id)
JOIN facilities f USING(facility_id) JOIN pop p USING(facility_id)
GROUP BY f.name, i.incident_type;

-- 3. Monthly incidents with running total and month-over-month change (window functions)
WITH m AS (SELECT substr(incident_date,1,7) AS month, COUNT(*) AS n FROM incidents GROUP BY 1)
SELECT month, n, SUM(n) OVER (ORDER BY month) AS running_total,
       n - LAG(n) OVER (ORDER BY month) AS mom_change
FROM m;

-- 4. Rank facilities by high-severity incidents within each state
SELECT * FROM (
  SELECT f.state, f.name, COUNT(*) AS high_sev,
         RANK() OVER (PARTITION BY f.state ORDER BY COUNT(*) DESC) AS rnk
  FROM incidents i JOIN residents r USING(resident_id) JOIN facilities f USING(facility_id)
  WHERE i.severity='High' GROUP BY f.state, f.name) WHERE rnk<=3;

-- 5. Average length of stay by care level
SELECT care_level, ROUND(AVG(julianday(discharge_date)-julianday(admit_date)),0) AS avg_los_days
FROM residents WHERE discharge_date IS NOT NULL AND discharge_date>=admit_date GROUP BY care_level;
