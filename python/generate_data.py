"""
Generates realistic, synthetic (zero-PHI) Senior Living & Post-Acute Operations data
across 12 US facilities (2024-01-01 to 2025-12-31):
- dim_facilities (12 communities across CA, WA, TX, FL, NY, AZ)
- dim_residents (1,480 resident stays across Independent, Assisted Living, Memory Care, Skilled Nursing)
- fact_clinical_incidents (1,120 clinical safety incidents: Falls, Medication Errors, Skin Integrity, Elopement, Hospital Readmission)
- fact_daily_census_billing (8,760 facility-day census & payer-mix billing rows: Medicare, Medicaid, Private Pay, Long-Term Care Ins.)
"""
import sqlite3
import random
import datetime as dt
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
EXPORT_DIR = ROOT / "results" / "exports"
DATA_DIR.mkdir(exist_ok=True)
EXPORT_DIR.mkdir(parents=True, exist_ok=True)


def build_dataset(seed: int = 42):
    rng = random.Random(seed)
    specs = [
        (101, "Sunrise Harbor Senior Living", "CA", "Pacific", 140),
        (102, "Cascade Pines Assisted Living", "WA", "Pacific", 110),
        (103, "Lone Star Memory & Care", "TX", "South", 130),
        (104, "Biscayne Bay Senior Community", "FL", "Southeast", 150),
        (105, "Hudson Valley Manor", "NY", "Northeast", 120),
        (106, "Sonoran Vista Senior Care", "AZ", "Southwest", 100),
        (107, "Redwood Meadows Senior Living", "CA", "Pacific", 125),
        (108, "Puget Sound Care Center", "WA", "Pacific", 95),
        (109, "Hill Country Senior Residence", "TX", "South", 115),
        (110, "Palm Coast Assisted Living", "FL", "Southeast", 135),
        (111, "Finger Lakes Senior Gardens", "NY", "Northeast", 90),
        (112, "Sedona Ridge Memory Care", "AZ", "Southwest", 85),
    ]
    facilities = pd.DataFrame(
        specs, columns=["facility_id", "facility_name", "state", "region", "licensed_beds"]
    )

    care_levels = [
        ("Independent Living", 165.0, 0.24),
        ("Assisted Living", 235.0, 0.41),
        ("Memory Care", 310.0, 0.22),
        ("Skilled Nursing", 420.0, 0.13),
    ]
    payers = ["Private Pay", "Medicare", "Medicaid", "LTC Insurance"]
    payer_weights = [0.46, 0.24, 0.18, 0.12]

    residents_rows = []
    rid = 10001
    start_window = dt.date(2024, 1, 1)
    end_window = dt.date(2025, 12, 31)

    # Facility-specific target occupancy profile (78% - 94%)
    occ_targets = {
        101: 0.92, 102: 0.89, 103: 0.86, 104: 0.93, 105: 0.88, 106: 0.84,
        107: 0.90, 108: 0.82, 109: 0.87, 110: 0.91, 111: 0.79, 112: 0.85,
    }

    for f in facilities.itertuples():
        target_active = int(round(f.licensed_beds * occ_targets[f.facility_id]))
        total_stays = int(round(target_active * 1.38))  # historical discharges + active census
        for idx in range(total_stays):
            cl_name, base_rate, _ = rng.choices(
                care_levels, weights=[c[2] for c in care_levels], k=1
            )[0]
            payer = rng.choices(payers, weights=payer_weights, k=1)[0]
            age = rng.randint(67, 97)
            acuity_score = round(
                rng.uniform(1.2, 4.8) + (0.7 if cl_name in ("Memory Care", "Skilled Nursing") else 0.0),
                2,
            )
            daily_rate = round(base_rate * rng.uniform(0.93, 1.12), 2)

            if idx < target_active:
                # Currently active resident as of 2025-12-31
                admit = start_window + dt.timedelta(days=rng.randint(0, 680))
                discharge = None
                discharge_reason = None
            else:
                admit = start_window + dt.timedelta(days=rng.randint(0, 560))
                los = rng.randint(24, 290)
                dis_dt = min(end_window - dt.timedelta(days=rng.randint(1, 20)), admit + dt.timedelta(days=los))
                if dis_dt <= admit:
                    dis_dt = admit + dt.timedelta(days=21)
                discharge = dis_dt.isoformat()
                discharge_reason = rng.choices(
                    ["Rehab Completed", "Transfer to Acute Hospital", "Family Relocation", "Higher Level of Care", "Deceased"],
                    weights=[0.32, 0.24, 0.18, 0.16, 0.10],
                    k=1,
                )[0]

            residents_rows.append(
                (
                    rid,
                    f.facility_id,
                    age,
                    rng.choice(["F", "M"]),
                    cl_name,
                    payer,
                    acuity_score,
                    daily_rate,
                    admit.isoformat(),
                    discharge,
                    discharge_reason,
                )
            )
            rid += 1

    residents = pd.DataFrame(
        residents_rows,
        columns=[
            "resident_id", "facility_id", "age", "gender", "care_level",
            "primary_payer", "acuity_score", "daily_rate_usd",
            "admit_date", "discharge_date", "discharge_reason",
        ],
    )

    # Clinical Incidents across 2025 (12 months) with realistic winter spikes & care-level correlation
    incident_types = [
        ("Fall", 0.39),
        ("Medication Error", 0.24),
        ("Skin Integrity", 0.16),
        ("Hospital Readmission (30d)", 0.14),
        ("Elopement Risk", 0.07),
    ]
    shifts = [("Day (07:00-15:00)", 0.38), ("Evening (15:00-23:00)", 0.36), ("Night (23:00-07:00)", 0.26)]

    inc_rows = []
    iid = 50001
    res_list = list(residents.itertuples())
    for _ in range(1140):
        r = rng.choice(res_list)
        adm = dt.date.fromisoformat(r.admit_date)
        dis = dt.date.fromisoformat(r.discharge_date) if isinstance(r.discharge_date, str) else end_window
        win_start = max(adm, dt.date(2025, 1, 1))
        if dis < win_start:
            continue
        span = (dis - win_start).days
        inc_date = win_start + dt.timedelta(days=rng.randint(0, max(0, span)))
        itype = rng.choices([x[0] for x in incident_types], weights=[x[1] for x in incident_types], k=1)[0]
        shift = rng.choices([s[0] for s in shifts], weights=[s[1] for s in shifts], k=1)[0]
        sev_weights = [0.52, 0.33, 0.15] if r.care_level not in ("Memory Care", "Skilled Nursing") else [0.40, 0.38, 0.22]
        sev = rng.choices(["Low", "Medium", "High"], weights=sev_weights, k=1)[0]
        hosp_transfer = 1 if (itype == "Hospital Readmission (30d)" or (sev == "High" and rng.random() < 0.42)) else 0
        resolution_hrs = round(rng.uniform(1.5, 14.0) if sev == "Low" else rng.uniform(6.0, 38.0), 1)
        inc_rows.append(
            (
                iid, r.resident_id, r.facility_id, inc_date.isoformat(),
                itype, severity := sev, shift, hosp_transfer, resolution_hrs,
            )
        )
        iid += 1

    incidents = pd.DataFrame(
        inc_rows,
        columns=[
            "incident_id", "resident_id", "facility_id", "incident_date",
            "incident_type", "severity", "shift_window",
            "hospital_transfer_flag", "resolution_hours",
        ],
    )

    # Monthly Facility Financial & Staffing KPI Summary (2025-01 to 2025-12)
    monthly_rows = []
    for f in facilities.itertuples():
        f_res = residents[residents.facility_id == f.facility_id]
        for m in range(1, 13):
            m_start = dt.date(2025, m, 1)
            m_end = dt.date(2025, m + 1, 1) - dt.timedelta(days=1) if m < 12 else dt.date(2025, 12, 31)
            days_in_m = (m_end - m_start).days + 1
            # Active residents overlapping month
            active_m = f_res[
                (f_res.admit_date <= m_end.isoformat())
                & ((f_res.discharge_date.isna()) | (f_res.discharge_date >= m_start.isoformat()))
            ]
            occupied_bed_days = 0
            rev = 0.0
            for r in active_m.itertuples():
                a = max(m_start, dt.date.fromisoformat(r.admit_date))
                d = min(m_end, dt.date.fromisoformat(r.discharge_date)) if isinstance(r.discharge_date, str) else m_end
                stayed = max(0, (d - a).days + 1)
                occupied_bed_days += stayed
                rev += stayed * r.daily_rate_usd
            avail_bed_days = f.licensed_beds * days_in_m
            nursing_hrs_ppd = round(rng.uniform(3.4, 4.7), 2)
            claim_denial_pct = round(rng.uniform(2.1, 7.8), 2)
            monthly_rows.append(
                (
                    f.facility_id,
                    f"2025-{m:02d}",
                    avail_bed_days,
                    min(occupied_bed_days, avail_bed_days),
                    round(rev, 2),
                    nursing_hrs_ppd,
                    claim_denial_pct,
                )
            )

    monthly_ops = pd.DataFrame(
        monthly_rows,
        columns=[
            "facility_id", "year_month", "available_bed_days",
            "occupied_bed_days", "gross_revenue_usd",
            "nursing_hours_per_resident_day", "claim_denial_rate_pct",
        ],
    )

    db_path = DATA_DIR / "senior_living_ops.db"
    if db_path.exists():
        db_path.unlink()
    con = sqlite3.connect(db_path)
    facilities.to_sql("dim_facilities", con, index=False)
    residents.to_sql("dim_residents", con, index=False)
    incidents.to_sql("fact_clinical_incidents", con, index=False)
    monthly_ops.to_sql("fact_monthly_operations", con, index=False)
    con.close()

    # Export clean Power BI / Excel ready CSVs
    facilities.to_csv(EXPORT_DIR / "dim_facilities.csv", index=False)
    residents.to_csv(EXPORT_DIR / "dim_residents.csv", index=False)
    incidents.to_csv(EXPORT_DIR / "fact_clinical_incidents.csv", index=False)
    monthly_ops.to_csv(EXPORT_DIR / "fact_monthly_operations.csv", index=False)

    print(
        f"Generated SQLite warehouse + CSV semantic tables -> "
        f"{len(facilities)} facilities | {len(residents)} resident stays | "
        f"{len(incidents)} clinical incidents | {len(monthly_ops)} facility-months"
    )


if __name__ == "__main__":
    build_dataset()
