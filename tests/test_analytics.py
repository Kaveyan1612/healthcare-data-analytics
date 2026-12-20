import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "senior_living_ops.db"


def test_warehouse_tables_and_row_counts():
    con = sqlite3.connect(DB_PATH)
    fac = pd.read_sql("SELECT * FROM dim_facilities", con)
    res = pd.read_sql("SELECT * FROM dim_residents", con)
    inc = pd.read_sql("SELECT * FROM fact_clinical_incidents", con)
    ops = pd.read_sql("SELECT * FROM fact_monthly_operations", con)
    con.close()

    assert len(fac) == 12
    assert len(res) >= 1500
    assert len(inc) >= 900
    assert len(ops) == 144  # 12 facilities * 12 months


def test_dbt_materialized_models_integrity():
    con = sqlite3.connect(DB_PATH)
    stg = pd.read_sql("SELECT * FROM stg_residents", con)
    fct = pd.read_sql("SELECT * FROM fct_facility_monthly", con)
    con.close()

    assert stg["resident_id"].is_unique
    assert (stg["length_of_stay_days"] >= 0).all()
    assert len(fct) == 144
    assert ((fct["occupancy_pct"] > 0) & (fct["occupancy_pct"] <= 100)).all()
    assert (fct["revpor_usd"] > 100).all()


def test_deliverable_artifacts_exist():
    assert (ROOT / "results" / "sql_kpi_report.md").exists()
    assert (ROOT / "results" / "exports" / "Senior_Living_Executive_Report_2025.xlsx").exists()
    assert (ROOT / "assets" / "dashboard_preview.png").exists()
    assert (ROOT / "assets" / "kpi_overview_charts.png").exists()
    assert (ROOT / "dashboard" / "index.html").exists()
