"""Data-quality validation: flags anomalies like an ingestion-pipeline check."""
import sqlite3, pandas as pd
con = sqlite3.connect("data/senior_living.db")
res = pd.read_sql("select * from residents", con)
fac = pd.read_sql("select facility_id from facilities", con)
checks = {
 "age_out_of_range (0-120)": res[(res.age<0)|(res.age>120)],
 "discharge_before_admit": res[res.discharge_date.notna() & (res.discharge_date<res.admit_date)],
 "orphan_facility_id": res[~res.facility_id.isin(fac.facility_id)],
 "duplicate_resident_id": res[res.resident_id.duplicated(keep=False)],
 "null_admit_date": res[res.admit_date.isna()],
}
failed = 0
for name, bad in checks.items():
    status = "PASS" if bad.empty else "FAIL"; failed += not bad.empty
    print(f"[{status}] {name}: {len(bad)} rows", bad.resident_id.tolist()[:5] if len(bad) else "")
raise SystemExit(1 if failed else 0)
