"""
Executes the full Healthcare & Senior-Living Analytics Suite:
1. Compiles & materializes dbt staging/mart SQL models and runs schema tests.
2. Runs all 6 SQL queries from sql/analytics.sql and writes results/sql_kpi_report.md.
3. Exports multi-sheet Excel Executive Workbook (results/exports/Senior_Living_Executive_Report_2025.xlsx).
4. Generates executive 4-panel KPI chart PNG (assets/kpi_overview_charts.png) and interactive HTML dashboard (dashboard/index.html).
"""
import re
import json
import sqlite3
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "senior_living_ops.db"
RESULTS_DIR = ROOT / "results"
EXPORT_DIR = RESULTS_DIR / "exports"
ASSETS_DIR = ROOT / "assets"
DASH_DIR = ROOT / "dashboard"


def df_to_md(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    header = "| " + " | ".join(cols) + " |"
    sep = "| " + " | ".join(["---"] * len(cols)) + " |"
    rows = []
    for _, row in df.iterrows():
        vals = [str(row[c]) if pd.notna(row[c]) else "" for c in cols]
        rows.append("| " + " | ".join(vals) + " |")
    return "\n".join([header, sep] + rows)


def compile_dbt_sql(raw_sql: str) -> str:
    sql = re.sub(r"\{\{\s*source\(\s*'[^']+'\s*,\s*'([^']+)'\s*\)\s*\}\}", r"\1", raw_sql)
    sql = re.sub(r"\{\{\s*ref\(\s*'([^']+)'\s*\)\s*\}\}", r"\1", sql)
    return sql


def materialize_and_test_dbt(con: sqlite3.Connection):
    for model_name in ["stg_residents", "fct_facility_monthly"]:
        raw = (ROOT / "dbt_models" / f"{model_name}.sql").read_text()
        compiled = compile_dbt_sql(raw)
        con.execute(f"DROP TABLE IF EXISTS {model_name}")
        con.execute(f"CREATE TABLE {model_name} AS {compiled}")
    con.commit()

    stg = pd.read_sql("SELECT * FROM stg_residents", con)
    fct = pd.read_sql("SELECT * FROM fct_facility_monthly", con)
    fac = pd.read_sql("SELECT facility_id FROM dim_facilities", con)

    assert stg["resident_id"].is_unique and stg["resident_id"].notna().all()
    assert stg["facility_id"].isin(fac["facility_id"]).all()
    assert set(stg["stay_status"].unique()).issubset({"Active", "Discharged"})
    assert fct[["facility_id", "year_month", "occupancy_pct"]].notna().all().all()

    fct.to_csv(EXPORT_DIR / "fct_facility_monthly_mart.csv", index=False)
    print(f"[dbt] Materialized & passed schema tests: stg_residents ({len(stg)} rows), fct_facility_monthly ({len(fct)} rows)")
    return stg, fct


def run_sql_suite(con: sqlite3.Connection):
    sql_text = (ROOT / "sql" / "analytics.sql").read_text()
    blocks = [b.strip() for b in sql_text.split("-- Q")[1:] if b.strip()]
    outputs = {}
    md_sections = [
        "# Executed SQL KPI Results — Senior Living Operations (FY 2025)\n",
        "> Automatically generated from `sql/analytics.sql` against `data/senior_living_ops.db` (12 US communities, 1,691 resident stays, 1,019 clinical incidents).\n",
    ]
    for blk in blocks:
        lines = blk.splitlines()
        title = "Q" + lines[0].strip()
        query = "\n".join(lines[1:]).strip().rstrip(";")
        df = pd.read_sql(query, con)
        key = title.split(":")[0]
        outputs[key] = (title, df)
        md_sections.append(f"## {title}\n\n{df_to_md(df)}\n")

    (RESULTS_DIR / "sql_kpi_report.md").write_text("\n".join(md_sections))
    print(f"[SQL] Executed {len(outputs)} analytical queries -> results/sql_kpi_report.md")
    return outputs


def export_excel(outputs: dict, fct: pd.DataFrame):
    xlsx_path = EXPORT_DIR / "Senior_Living_Executive_Report_2025.xlsx"
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        outputs["Q1"][1].to_excel(writer, sheet_name="Executive_Facility_KPIs", index=False)
        outputs["Q2"][1].to_excel(writer, sheet_name="Clinical_Safety_Rates", index=False)
        outputs["Q3"][1].to_excel(writer, sheet_name="Monthly_Incident_Trend", index=False)
        outputs["Q4"][1].to_excel(writer, sheet_name="Regional_Risk_Rank", index=False)
        outputs["Q5"][1].to_excel(writer, sheet_name="Care_Payer_Cohorts", index=False)
        outputs["Q6"][1].to_excel(writer, sheet_name="Shift_Incident_Matrix", index=False)
        fct.to_excel(writer, sheet_name="dbt_Monthly_Mart", index=False)
    print(f"[Excel] Wrote 7-tab workbook -> {xlsx_path.relative_to(ROOT)}")


def build_charts(outputs: dict):
    plt.rcParams.update({
        "figure.facecolor": "#0b1120",
        "axes.facecolor": "#111827",
        "axes.edgecolor": "#334155",
        "axes.labelcolor": "#e2e8f0",
        "xtick.color": "#cbd5e1",
        "ytick.color": "#cbd5e1",
        "text.color": "#f8fafc",
        "grid.color": "#1e293b",
        "font.sans-serif": "DejaVu Sans",
    })
    fig, axes = plt.subplots(2, 2, figsize=(15, 9.5), dpi=160)
    fig.suptitle(
        "Senior Living Operations & Clinical Safety Executive Scorecard (FY 2025 — 12 US Communities)",
        fontsize=15, fontweight="bold", color="#f8fafc", y=0.97
    )

    # Panel 1: Facility Bed-Day Occupancy %
    q1 = outputs["Q1"][1].sort_values("fy25_bed_day_occ_pct", ascending=True)
    ax = axes[0, 0]
    short_names = [f"{r.facility_name.split()[0]} {r.facility_name.split()[1]} ({r.state})" for r in q1.itertuples()]
    colors = ["#10b981" if v >= 85 else "#f59e0b" if v >= 78 else "#ef4444" for v in q1["fy25_bed_day_occ_pct"]]
    bars = ax.barh(short_names, q1["fy25_bed_day_occ_pct"], color=colors, height=0.68)
    ax.axvline(85.0, color="#38bdf8", linestyle="--", linewidth=1.2, label="85% Target")
    ax.set_xlim(0, 105)
    ax.set_title("FY25 Bed-Day Occupancy % by Community", fontsize=11.5, fontweight="bold")
    ax.set_xlabel("Occupancy %")
    ax.grid(axis="x", alpha=0.4)
    for b in bars:
        w = b.get_width()
        ax.text(w + 1.0, b.get_y() + b.get_height()/2, f"{w:.1f}%", va="center", fontsize=8.5)
    ax.legend(loc="lower right", facecolor="#1e293b", edgecolor="#334155")

    # Panel 2: Monthly Incidents & High-Severity Trend
    q3 = outputs["Q3"][1]
    ax = axes[0, 1]
    months = [m[5:] for m in q3["year_month"]]
    ax.plot(months, q3["incidents"], marker="o", linewidth=2.3, color="#38bdf8", label="Total Incidents")
    ax.bar(months, q3["high_severity"], color="#ef4444", alpha=0.75, width=0.48, label="High-Severity")
    ax.set_title("2025 Monthly Clinical Incidents & High-Severity Volume", fontsize=11.5, fontweight="bold")
    ax.set_xlabel("Month (2025)")
    ax.set_ylabel("Incident Count")
    ax.grid(True, alpha=0.4)
    ax.legend(facecolor="#1e293b", edgecolor="#334155")

    # Panel 3: Care-Level Average Daily Rate vs Acuity
    q5 = outputs["Q5"][1].groupby("care_level", as_index=False).agg(
        stays=("resident_stays", "sum"),
        avg_rate=("avg_daily_rate_usd", "mean"),
        avg_acuity=("avg_acuity", "mean"),
    ).sort_values("avg_rate")
    ax = axes[1, 0]
    b3 = ax.bar(q5["care_level"], q5["avg_rate"], color=["#6366f1", "#38bdf8", "#f59e0b", "#10b981"], width=0.52)
    ax.set_title("Average Daily Rate ($ USD) & Resident Acuity by Care Level", fontsize=11.5, fontweight="bold")
    ax.set_ylabel("Avg Daily Rate ($ USD)")
    ax.set_ylim(0, max(q5["avg_rate"]) * 1.22)
    ax.grid(axis="y", alpha=0.4)
    for bar, (_, r) in zip(b3, q5.iterrows()):
        ax.text(
            bar.get_x() + bar.get_width()/2, bar.get_height() + 8,
            f"${r.avg_rate:.0f}/d\n(Acuity {r.avg_acuity:.1f})",
            ha="center", fontsize=8.5
        )

    # Panel 4: Incident Rate per 1,000 Occupied Bed-Days vs Hospital Transfer %
    q2 = outputs["Q2"][1]
    ax = axes[1, 1]
    sc = ax.scatter(
        q2["incidents_per_1000_bed_days"],
        q2["hospital_transfer_rate_pct"],
        s=q2["high_sev_incidents"] * 14 + 50,
        c=q2["high_sev_incidents"],
        cmap="YlOrRd",
        alpha=0.9,
        edgecolors="#f8fafc",
    )
    for r in q2.itertuples():
        ax.annotate(
            r.facility_name.split()[0],
            (r.incidents_per_1000_bed_days, r.hospital_transfer_rate_pct),
            textcoords="offset points", xytext=(5, 4), fontsize=8
        )
    ax.set_title("Safety Risk Matrix: Incidents / 1k Bed-Days vs Hospital Transfer %", fontsize=11.5, fontweight="bold")
    ax.set_xlabel("Incidents per 1,000 Occupied Bed-Days")
    ax.set_ylabel("Hospital Transfer Rate (%)")
    ax.grid(True, alpha=0.4)
    cbar = fig.colorbar(sc, ax=ax)
    cbar.set_label("High-Severity Incidents")

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    out_png = ASSETS_DIR / "kpi_overview_charts.png"
    fig.savefig(out_png)
    plt.close(fig)
    print(f"[Charts] Saved 4-panel executive scorecard -> {out_png.relative_to(ROOT)}")


def build_interactive_dashboard(outputs: dict, fct: pd.DataFrame):
    q1 = outputs["Q1"][1]
    q2 = outputs["Q2"][1]
    q3 = outputs["Q3"][1]
    q6 = outputs["Q6"][1]

    total_beds = int(q1["licensed_beds"].sum())
    active_census = int(q1["current_census"].sum())
    overall_occ = round(100.0 * fct["occupied_bed_days"].sum() / fct["available_bed_days"].sum(), 1)
    total_rev_m = round(q1["annual_revenue_usd"].sum() / 1e6, 2)
    revpor = round(fct["gross_revenue_usd"].sum() / fct["occupied_bed_days"].sum(), 2)
    total_inc = int(q2["total_incidents"].sum())
    inc_rate = round(1000.0 * total_inc / fct["occupied_bed_days"].sum(), 2)
    avg_denial = round(fct["claim_denial_rate_pct"].mean(), 2)

    merged_fac = q1.merge(
        q2[["facility_name", "total_incidents", "high_sev_incidents", "incidents_per_1000_bed_days", "hospital_transfer_rate_pct"]],
        on="facility_name",
    )
    fac_records = merged_fac.to_dict(orient="records")
    monthly_records = q3.to_dict(orient="records")
    shift_records = q6.sort_values("incident_count", ascending=False).to_dict(orient="records")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Senior Living Operations & Clinical Safety Executive Dashboard</title>
<style>
  :root {{
    --bg: #0b1120; --card: #111827; --border: #1f2937; --accent: #38bdf8;
    --green: #10b981; --amber: #f59e0b; --red: #ef4444; --text: #f8fafc; --muted: #94a3b8;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--text); padding: 22px 28px; }}
  .topbar {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid var(--border); padding-bottom: 14px; margin-bottom: 18px; flex-wrap: wrap; gap: 12px; }}
  .topbar h1 {{ font-size: 20px; font-weight: 700; letter-spacing: -0.3px; }}
  .topbar .sub {{ color: var(--muted); font-size: 13px; margin-top: 3px; }}
  .filters {{ display: flex; gap: 10px; align-items: center; }}
  select {{ background: var(--card); color: var(--text); border: 1px solid #334155; padding: 7px 12px; border-radius: 6px; font-size: 13px; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 12px; margin-bottom: 18px; }}
  .kpi {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 14px 16px; }}
  .kpi .label {{ color: var(--muted); font-size: 11.5px; text-transform: uppercase; letter-spacing: 0.5px; }}
  .kpi .val {{ font-size: 23px; font-weight: 700; margin-top: 6px; color: var(--text); }}
  .kpi .hint {{ font-size: 11.5px; margin-top: 4px; color: var(--green); }}
  .mid-grid {{ display: grid; grid-template-columns: 1.35fr 1fr; gap: 16px; margin-bottom: 18px; }}
  .panel {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 16px 18px; }}
  .panel h2 {{ font-size: 14.5px; font-weight: 600; margin-bottom: 12px; color: #e2e8f0; display: flex; justify-content: space-between; }}
  .bar-row {{ display: grid; grid-template-columns: 185px 1fr 56px; align-items: center; gap: 10px; margin-bottom: 7px; font-size: 12.5px; }}
  .bar-track {{ background: #1e293b; height: 11px; border-radius: 99px; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 99px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
  th {{ text-align: left; color: var(--muted); font-weight: 600; padding: 8px 8px; border-bottom: 1px solid #334155; font-size: 11.5px; text-transform: uppercase; }}
  td {{ padding: 8px 8px; border-bottom: 1px solid var(--border); }}
  .badge {{ padding: 2px 8px; border-radius: 99px; font-size: 11px; font-weight: 600; }}
  .b-ok {{ background: rgba(16,185,129,0.16); color: #34d399; }}
  .b-warn {{ background: rgba(245,158,11,0.16); color: #fbbf24; }}
  .b-high {{ background: rgba(239,68,68,0.18); color: #f87171; }}
  .month-bars {{ display: grid; grid-template-columns: repeat(12, 1fr); gap: 8px; align-items: end; height: 175px; padding-top: 18px; }}
  .m-col {{ display: flex; flex-direction: column; align-items: center; gap: 4px; height: 100%; justify-content: flex-end; }}
  .m-stack {{ width: 100%; max-width: 28px; background: rgba(56,189,248,0.28); border: 1px solid #38bdf8; border-radius: 4px 4px 0 0; position: relative; display: flex; align-items: flex-end; }}
  .m-high {{ width: 100%; background: #ef4444; }}
  .m-lbl {{ font-size: 11px; color: var(--muted); }}
  .m-val {{ font-size: 11px; font-weight: 600; color: #cbd5e1; }}
</style>
</head>
<body>
  <div class="topbar">
    <div>
      <h1>Healthcare &amp; Senior Living Operations — Executive BI Dashboard (FY 2025)</h1>
      <div class="sub">Semantic Star Schema (SQL + Power BI DAX + dbt Marts) &bull; 12 US Communities &bull; Zero-PHI Synthetic Operations Warehouse</div>
    </div>
    <div class="filters">
      <label style="font-size:12.5px;color:var(--muted);">Region Filter:</label>
      <select id="regionFilter" onchange="renderDashboard()">
        <option value="ALL">All US Regions (12 Communities)</option>
        <option value="Pacific">Pacific (CA, WA)</option>
        <option value="Southeast">Southeast (FL)</option>
        <option value="South">South (TX)</option>
        <option value="Northeast">Northeast (NY)</option>
        <option value="Southwest">Southwest (AZ)</option>
      </select>
    </div>
  </div>

  <div class="kpi-grid" id="kpiCards">
    <div class="kpi"><div class="label">Active Census / Beds</div><div class="val" id="kCensus">{active_census} / {total_beds}</div><div class="hint">Point-in-time active stays</div></div>
    <div class="kpi"><div class="label">FY25 Bed-Day Occupancy</div><div class="val" id="kOcc">{overall_occ}%</div><div class="hint">Benchmark Target: 85.0%</div></div>
    <div class="kpi"><div class="label">FY25 Gross Revenue</div><div class="val" id="kRev">${total_rev_m}M</div><div class="hint">Across 4 care levels</div></div>
    <div class="kpi"><div class="label">RevPOR (Per Occ. Day)</div><div class="val" id="kRevpor">${revpor}</div><div class="hint">Weighted payer-mix rate</div></div>
    <div class="kpi"><div class="label">Incident Rate / 1k Days</div><div class="val" id="kInc">{inc_rate}</div><div class="hint" style="color:#38bdf8;">{total_inc} total FY25 events</div></div>
    <div class="kpi"><div class="label">Avg Claim Denial Rate</div><div class="val" id="kDenial">{avg_denial}%</div><div class="hint" style="color:#fbbf24;">Payer QA monitoring</div></div>
  </div>

  <div class="mid-grid">
    <div class="panel">
      <h2><span>Community Bed-Day Occupancy % vs Target (85%)</span><span style="color:var(--muted);font-size:12px;">DAX: DIVIDE([Occupied Bed Days], [Available Bed Days])</span></h2>
      <div id="occBars"></div>
    </div>
    <div class="panel">
      <h2><span>2025 Monthly Clinical Incidents (Blue) &amp; High-Severity (Red)</span><span style="color:var(--muted);font-size:12px;">Window SQL: YTD &amp; MoM</span></h2>
      <div class="month-bars" id="monthChart"></div>
      <div style="margin-top:14px;border-top:1px solid var(--border);padding-top:10px;">
        <div style="font-size:12.5px;font-weight:600;margin-bottom:6px;color:#cbd5e1;">Top Shift &amp; Clinical Risk Hotspots (FY25)</div>
        <table>
          <thead><tr><th>Incident Type</th><th>Peak Shift Window</th><th>Events</th><th>Transfer %</th></tr></thead>
          <tbody id="shiftBody"></tbody>
        </table>
      </div>
    </div>
  </div>

  <div class="panel">
    <h2><span>Community Operational &amp; Clinical Safety Scorecard (dbt Mart Rollup)</span><span style="color:var(--muted);font-size:12px;">Sorted by Bed-Day Occupancy %</span></h2>
    <table>
      <thead>
        <tr>
          <th>Community</th><th>State</th><th>Region</th><th>Beds</th><th>Active Census</th>
          <th>FY25 Occupancy</th><th>RevPOR ($/d)</th><th>FY25 Revenue</th>
          <th>NHPPD</th><th>Incidents / 1k Days</th><th>High-Sev</th><th>Hosp. Transfer %</th>
        </tr>
      </thead>
      <tbody id="facTable"></tbody>
    </table>
  </div>

<script>
const FACILITIES = {json.dumps(fac_records)};
const MONTHLY = {json.dumps(monthly_records)};
const SHIFTS = {json.dumps(shift_records[:4])};

function renderDashboard() {{
  const reg = document.getElementById('regionFilter').value;
  const rows = reg === 'ALL' ? FACILITIES : FACILITIES.filter(r => r.region === reg);

  const beds = rows.reduce((s, r) => s + r.licensed_beds, 0);
  const census = rows.reduce((s, r) => s + r.current_census, 0);
  const avgOcc = (rows.reduce((s, r) => s + r.fy25_bed_day_occ_pct, 0) / rows.length).toFixed(1);
  const revM = (rows.reduce((s, r) => s + r.annual_revenue_usd, 0) / 1e6).toFixed(2);
  const avgRevpor = (rows.reduce((s, r) => s + r.rev_per_occupied_day_usd, 0) / rows.length).toFixed(2);
  const avgIncRate = (rows.reduce((s, r) => s + r.incidents_per_1000_bed_days, 0) / rows.length).toFixed(2);
  const avgDenial = (rows.reduce((s, r) => s + r.avg_denial_pct, 0) / rows.length).toFixed(2);

  document.getElementById('kCensus').textContent = `${{census}} / ${{beds}}`;
  document.getElementById('kOcc').textContent = `${{avgOcc}}%`;
  document.getElementById('kRev').textContent = `$${{revM}}M`;
  document.getElementById('kRevpor').textContent = `$${{avgRevpor}}`;
  document.getElementById('kInc').textContent = avgIncRate;
  document.getElementById('kDenial').textContent = `${{avgDenial}}%`;

  document.getElementById('occBars').innerHTML = rows.map(r => {{
    const col = r.fy25_bed_day_occ_pct >= 85 ? '#10b981' : (r.fy25_bed_day_occ_pct >= 78 ? '#f59e0b' : '#ef4444');
    const shortName = r.facility_name.replace(' Senior Living','').replace(' Assisted Living','').replace(' Senior Community','');
    return `<div class="bar-row">
      <span style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${{shortName}} (${{r.state}})</span>
      <div class="bar-track"><div class="bar-fill" style="width:${{r.fy25_bed_day_occ_pct}}%;background:${{col}};"></div></div>
      <span style="text-align:right;font-weight:600;">${{r.fy25_bed_day_occ_pct}}%</span>
    </div>`;
  }}).join('');

  document.getElementById('facTable').innerHTML = rows.map(r => {{
    const badge = r.fy25_bed_day_occ_pct >= 85 ? 'b-ok' : 'b-warn';
    const rBadge = r.incidents_per_1000_bed_days >= 2.8 ? 'b-high' : 'b-ok';
    return `<tr>
      <td style="font-weight:600;">${{r.facility_name}}</td>
      <td>${{r.state}}</td><td>${{r.region}}</td><td>${{r.licensed_beds}}</td><td>${{r.current_census}}</td>
      <td><span class="badge ${{badge}}">${{r.fy25_bed_day_occ_pct}}%</span></td>
      <td>$${{r.rev_per_occupied_day_usd.toFixed(2)}}</td>
      <td>$${{(r.annual_revenue_usd/1e6).toFixed(2)}}M</td>
      <td>${{r.avg_nhppd}}</td>
      <td><span class="badge ${{rBadge}}">${{r.incidents_per_1000_bed_days}}</span></td>
      <td>${{r.high_sev_incidents}}</td>
      <td>${{r.hospital_transfer_rate_pct}}%</td>
    </tr>`;
  }}).join('');
}}

const maxM = Math.max(...MONTHLY.map(m => m.incidents));
document.getElementById('monthChart').innerHTML = MONTHLY.map(m => {{
  const hPct = Math.round((m.incidents / maxM) * 125);
  const sevPct = Math.round((m.high_severity / m.incidents) * 100);
  return `<div class="m-col">
    <div class="m-val">${{m.incidents}}</div>
    <div class="m-stack" style="height:${{hPct}}px;"><div class="m-high" style="height:${{sevPct}}%;"></div></div>
    <div class="m-lbl">${{m.year_month.slice(5)}}</div>
  </div>`;
}}).join('');

document.getElementById('shiftBody').innerHTML = SHIFTS.map(s => `<tr>
  <td>${{s.incident_type}}</td><td>${{s.shift_window}}</td><td>${{s.incident_count}}</td><td>${{s.transfer_pct}}%</td>
</tr>`).join('');

renderDashboard();
</script>
</body>
</html>
"""
    out_html = DASH_DIR / "index.html"
    out_html.write_text(html)
    print(f"[Dashboard] Built interactive HTML BI dashboard -> {out_html.relative_to(ROOT)}")


def main():
    con = sqlite3.connect(DB_PATH)
    _, fct = materialize_and_test_dbt(con)
    outputs = run_sql_suite(con)
    export_excel(outputs, fct)
    build_charts(outputs)
    build_interactive_dashboard(outputs, fct)
    con.close()


if __name__ == "__main__":
    main()
