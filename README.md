# Healthcare & Senior Living Operations Analytics Suite

End-to-end **SQL + Power BI (DAX & Power Query) + dbt + Python (pandas)** analytics warehouse and executive BI deliverable built around **US Senior Living & Post-Acute Care Operations** (12 communities across 5 US regions, **1,691** resident stays, **1,019** clinical safety incidents, and **144** facility-months of census/revenue telemetry — 100% synthetic, zero PHI).

![Executive BI Dashboard Preview](assets/dashboard_preview.png)

---

## Practical Executive Findings (FY 2025 Executed Output)

| Operational KPI | Executed FY 2025 Result | Analytical Finding / Actionable Takeaway |
| :--- | :--- | :--- |
| **Active Census / Licensed Capacity** | **1,225 / 1,395 beds** (`87.8%` point-in-time) | Strong year-end active census across 12 communities; **Biscayne Bay (FL)** leads point-in-time occupancy at `93.3%`. |
| **FY25 Bed-Day Occupancy %** | **78.4% portfolio bed-day occupancy** | **Sunrise Harbor (CA)** (`87.8%`) and **Palm Coast (FL)** (`84.9%`) meet/approach the `85%` target; **Finger Lakes (NY)** (`69.0%`) flagged for census fill-rate intervention. |
| **FY25 Gross Revenue & RevPOR** | **$105.19M** (`$261.51` RevPOR / occupied day) | Care-level rate progression scales cleanly with acuity: Independent (`$169/d`), Assisted (`$241/d`), Memory Care (`$319/d`), Skilled Nursing (`$430/d`). |
| **Clinical Incident Rate** | **2.54 incidents / 1,000 occupied bed-days** | `1,019` total FY25 clinical events; **Cascade Pines (WA)** (`3.19 / 1k days`, `28.2%` hospital transfer) and **Biscayne Bay (FL)** (`3.17 / 1k days`, `27` high-severity) prioritized for fall-prevention rounding. |
| **Shift & Clinical Risk Hotspot** | **Falls represent 39% of all incidents** | Day (`161` falls) and Evening (`149` falls) shifts account for `76%` of fall volume; Q4 winter months (`Oct–Dec`) show elevated monthly volume (`103–109` events/month). |
| **Payer Claim Denial Rate** | **4.81% portfolio average** | Ranges from `3.91%` (**Biscayne Bay**) to `5.49%` (**Sunrise Harbor**), highlighting Medicare/Medicaid pre-submission QA opportunities. |

![4-Panel KPI Scorecard](assets/kpi_overview_charts.png)

---

## Architecture & Repository Deliverables

| Layer | Files | What It Delivers |
| :--- | :--- | :--- |
| **Star-Schema Warehouse Generator** | `python/generate_data.py` | Builds SQLite warehouse (`dim_facilities`, `dim_residents`, `fact_clinical_incidents`, `fact_monthly_operations`) + Power BI CSV semantic tables in `results/exports/`. |
| **Analytical SQL Suite (6 Queries)** | `sql/analytics.sql` & [`results/sql_kpi_report.md`](results/sql_kpi_report.md) | Multi-table joins, CTEs, aggregations, and window functions (`LAG`, `SUM OVER`, `DENSE_RANK`) for occupancy, RevPOR, safety rates per 1k bed-days, YTD/MoM trends, regional benchmarks, and shift troubleshooting. |
| **Power BI DAX & Power Query (M)** | `powerbi/measures.dax`, `powerbi/power_query_transformations.pq` | **14 DAX KPI measures** (`DIVIDE`, `CALCULATE`, `TOTALYTD`, `DATEADD`, `AVERAGEX`) + M script for type enforcement, age validation, and dynamic LOS derivation. |
| **dbt Staging, Marts & Schema Tests** | `dbt_models/stg_residents.sql`, `dbt_models/fct_facility_monthly.sql`, `dbt_models/schema.yml` | Modular staging and executive monthly mart (`144` facility-months) validated with `unique`, `not_null`, `accepted_values`, and foreign-key `relationships` tests. |
| **Executive Deliverables (Excel + BI UI)** | `results/exports/Senior_Living_Executive_Report_2025.xlsx`, `dashboard/index.html` | 7-tab formatted Excel workbook for client delivery + standalone interactive region-filterable HTML BI dashboard. |
| **Automated Test Suite** | `tests/test_analytics.py` | `pytest` verification of warehouse integrity, dbt mart bounds, and generated report artifacts. |

---

## Quickstart (Reproduce All Results Locally)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pandas matplotlib openpyxl pytest

python python/generate_data.py              # Build SQLite star schema + CSV semantic layer
python python/run_analytics_and_exports.py  # Materialize dbt marts, run SQL, build Excel + charts + dashboard
pytest -v                                   # Run automated schema & deliverable verification tests
```
