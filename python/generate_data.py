"""Generate synthetic (no real PHI) senior-living data into SQLite."""
import sqlite3, random, datetime as dt
import pandas as pd
random.seed(42)
facilities = pd.DataFrame({"facility_id": range(1, 9),
    "name": [f"Sunrise Community {i}" for i in range(1, 9)],
    "state": random.choices(["CA","WA","TX","NY","FL"], k=8),
    "licensed_beds": [random.choice([60,80,100,120]) for _ in range(8)]})
rows, rid = [], 1
for f in facilities.itertuples():
    for _ in range(int(f.licensed_beds*0.85)):
        adm = dt.date(2024,1,1)+dt.timedelta(days=random.randint(0,600))
        dis = adm+dt.timedelta(days=random.randint(30,500)) if random.random()<.4 else None
        rows.append((rid,f.facility_id,random.randint(65,98),random.choice(["Independent","Assisted","Memory Care"]),adm.isoformat(),dis.isoformat() if dis else None))
        rid += 1
residents = pd.DataFrame(rows, columns=["resident_id","facility_id","age","care_level","admit_date","discharge_date"])
# inject deliberate quality issues for the validation demo
residents.loc[5,"age"] = 212; residents.loc[9,"discharge_date"] = "2020-01-01"; residents.loc[20,"facility_id"] = 99
inc = []
for r in residents.sample(400, random_state=1).itertuples():
    d = dt.date(2025,1,1)+dt.timedelta(days=random.randint(0,364))
    inc.append((r.resident_id, d.isoformat(), random.choice(["Fall","Medication","Elopement","Skin"]), random.choice(["Low","Medium","High"])))
incidents = pd.DataFrame(inc, columns=["resident_id","incident_date","incident_type","severity"])
con = sqlite3.connect("data/senior_living.db")
for n,df in [("facilities",facilities),("residents",residents),("incidents",incidents)]:
    df.to_sql(n, con, if_exists="replace", index=False)
print("rows:", len(facilities), len(residents), len(incidents))
