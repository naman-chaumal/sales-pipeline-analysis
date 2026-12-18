import sqlite3, csv, sys, os
raw, db = sys.argv[1], sys.argv[2]
if os.path.exists(db): os.remove(db)
con = sqlite3.connect(db)
schema = {
 "accounts": "account TEXT PRIMARY KEY, sector TEXT, year_established INTEGER, revenue REAL, employees INTEGER, office_location TEXT, subsidiary_of TEXT",
 "products": "product TEXT PRIMARY KEY, series TEXT, sales_price INTEGER",
 "sales_teams": "sales_agent TEXT PRIMARY KEY, manager TEXT, regional_office TEXT",
 "sales_pipeline": "opportunity_id TEXT PRIMARY KEY, sales_agent TEXT, product TEXT, account TEXT, deal_stage TEXT, engage_date TEXT, close_date TEXT, close_value INTEGER",
}
for t, s in schema.items():
    con.execute(f"CREATE TABLE {t} ({s})")
    with open(os.path.join(raw, t+".csv"), newline="", encoding="utf-8") as f:
        r = csv.reader(f); cols = next(r)
        con.executemany(f"INSERT INTO {t} VALUES ({','.join('?'*len(cols))})", [[v if v != '' else None for v in row] for row in r])
con.commit()
print({t: con.execute(f"select count(*) from {t}").fetchone()[0] for t in schema})
print(con.execute("select typeof(close_value), typeof(revenue) from sales_pipeline, accounts limit 1").fetchone())
