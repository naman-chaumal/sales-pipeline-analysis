# Where B2B deals stall: sales pipeline analysis

**Tools:** SQL (SQLite), Python, Tableau Public

![Dashboard](images/dashboard.png)

- **Interactive dashboard:** [Where B2B Deals Stall on Tableau Public](https://public.tableau.com/app/profile/naman.sunil.chaumal/viz/WhereB2BDealsStallSalesPipelineAnalysis/WhereB2BDealsStall)
- **Portfolio:** [my Maven Analytics portfolio](https://mavenshowcase.com/profile/4861c310-8021-70ab-99db-ea1581886915)

## Why I built this
I spent four years in B2B sales, working the pipeline every day in Salesforce and MS Dynamics. The questions I used to ask on the sales floor were simple: which deals are stuck, who is closing, and where are we losing time. This project answers those questions with data instead of gut feel.

## The question
Where do deals stall in a B2B sales pipeline, and what should a sales manager do about it on Monday morning?

## Data
- **Source:** Maven Analytics Data Playground, "CRM Sales Opportunities" (public domain). It describes a fictional B2B computer hardware company.
- 8,800 opportunities engaged between Oct 2016 and Dec 2017, across 35 sales agents, 6 managers, 3 regional offices, 85 accounts and 7 products.
- Four tables: `sales_pipeline`, `sales_teams`, `accounts`, `products`, plus a data dictionary. All are in the `data/` folder.

## Cleaning
- Fixed a product name mismatch. The pipeline said "GTXPro" while the product table said "GTX Pro", which would have dropped those deals from any product join.
- Fixed the sector typo "technolgy".
- Labelled 1,425 open deals with no account as "Unassigned" so they still show up in groupings.
- Lost deals are recorded at $0, so deal size is measured on won deals only.
- Open-deal age is measured from Dec 31, 2017, the last date in the data, not from today.

## Key findings
1. **Most of the open pipeline is stuck.** 1,479 of 1,589 open deals (93%) had been in the Engaging stage for more than 90 days. That's about $3.7M at list price, and the West office holds 679 of them.
2. **Deals die early, not late.** Lost deals closed in 41 days on average against 52 for won deals. Deals that closed within 30 days were won 57% of the time, while deals that ran past 90 days were won 71% of the time.
3. **Win rate is flat, and volume makes the difference.** Every office sits between 62.6% and 63.9%, and every manager between 62.1% and 64.4%. The top rep, Darcel Schlecht, won $1.15M, more than double the next rep, mostly by closing far more deals (553) at an average win rate.

## What I'd recommend
- Hold a weekly review of every deal open past 90 days: either set a next step and a date, or close it out, starting with the West office.
- Tighten early qualification. Most quick exits are losses, so better discovery up front saves rep time.
- Look at how the top rep builds that volume of deals, and whether that approach can be shared with the team.

## Limits
- The company and the data are fictional.
- Lost deals don't record the stage they were lost at, so this looks at how long deals sit and how cycle length relates to winning, rather than drop-off by stage.
- The data's first close date is March 1, 2017, so Q1 covers one month.
- Prospecting deals have no dates, so they're left out of the timing analysis.

## How to run it
You need Python 3. The SQL runs on SQLite, which comes with Python, and you can also open the database in a tool like [DB Browser for SQLite](https://sqlitebrowser.org/).

```bash
# 1. Load the CSVs into a SQLite database
python load_to_sqlite.py data crm.db

# 2. Make a copy and run the cleaning steps and the eight queries on it
cp crm.db crm_clean.db
sqlite3 crm_clean.db < analysis.sql

# 3. Export one row per deal for Tableau (recreates deals_clean.csv)
python export_for_tableau.py crm_clean.db deals_clean.csv

# 4. Optional: redraw the dashboard image (needs matplotlib)
pip install matplotlib
python make_dashboard.py crm_clean.db images/dashboard.png
```

The `.db` files aren't in the repo, because steps 1 and 2 rebuild them in a few seconds.

## Files
| File | What it does |
|---|---|
| `data/` | The raw CSVs from Maven and the data dictionary |
| `questions.sql` | The eight business questions I set myself before writing any queries |
| `analysis.sql` | The cleaning steps, a reusable `deals` view, and the eight analysis queries |
| `load_to_sqlite.py` | Loads the CSVs into SQLite with proper column types |
| `export_for_tableau.py` | Writes `deals_clean.csv`, the data source behind the Tableau dashboard |
| `deals_clean.csv` | One row per deal (8,800 rows) with team, product, sector, cycle length and deal age |
| `make_dashboard.py` | Draws the one-page dashboard image with matplotlib |
| `images/dashboard.png` | The dashboard |

## About me
I'm Naman Chaumal, based in Vancouver. After four years in B2B sales, I'm moving into data analysis, starting with the sales data I know best. You can find me on [LinkedIn](https://www.linkedin.com/in/namanchaumal).
