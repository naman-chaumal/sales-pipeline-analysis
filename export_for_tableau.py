"""Write one row per deal from the cleaned database to deals_clean.csv, the data source for the Tableau dashboard.

Run after load_to_sqlite.py and analysis.sql:  python export_for_tableau.py crm_clean.db deals_clean.csv
"""
import csv, sqlite3, sys

db, out = sys.argv[1], sys.argv[2]
con = sqlite3.connect(db)
cur = con.execute("""
SELECT d.opportunity_id, d.sales_agent, d.manager, d.regional_office, d.product, d.series,
       pr.sales_price AS list_price, d.account, d.sector, d.deal_stage,
       CASE WHEN d.deal_stage IN ('Won','Lost') THEN 1 ELSE 0 END AS is_closed,
       CASE WHEN d.deal_stage = 'Won' THEN 1 ELSE 0 END AS is_won,
       d.engage_date, d.close_date, d.close_quarter, d.close_value,
       CAST(d.cycle_days AS INT) AS cycle_days,
       CASE WHEN d.cycle_days IS NULL THEN NULL
            WHEN d.cycle_days <= 30 THEN '0-30 days'
            WHEN d.cycle_days <= 60 THEN '31-60 days'
            WHEN d.cycle_days <= 90 THEN '61-90 days'
            ELSE '90+ days' END AS cycle_bucket,
       CAST(d.days_open AS INT) AS days_open,
       CASE WHEN d.days_open IS NULL THEN NULL
            WHEN d.days_open <= 30 THEN '0-30 days'
            WHEN d.days_open <= 90 THEN '31-90 days'
            ELSE '90+ days' END AS age_bucket,
       CASE WHEN d.days_open > 90 THEN 1 ELSE 0 END AS is_stalled
FROM deals d
LEFT JOIN products pr ON pr.product = d.product
""")
with open(out, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow([c[0] for c in cur.description])
    n = 0
    for row in cur:
        w.writerow(row); n += 1
print(n, "rows written to", out)
