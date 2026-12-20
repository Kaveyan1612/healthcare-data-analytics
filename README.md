# Healthcare & Senior-Living Data Analytics

End-to-end analytics project (synthetic data, no PHI) mirroring a healthcare implementation-analytics workflow.

| Skill | Where |
|---|---|
| SQL joins, aggregations, window functions | `sql/analytics.sql` |
| Data validation / anomaly flagging (Python, pandas) | `python/data_quality.py` |
| Power BI DAX + Power Query | `powerbi/measures.dax` |
| dbt-style staging/mart models + tests | `dbt_models/` |

## Run
```bash
pip install pandas
python python/generate_data.py      # builds data/senior_living.db
python python/data_quality.py       # catches 3 injected data issues
sqlite3 data/senior_living.db < sql/analytics.sql
```
