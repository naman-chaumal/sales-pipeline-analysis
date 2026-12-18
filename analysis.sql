-- Project 1: Where B2B deals stall
-- Data: Maven Analytics, CRM Sales Opportunities (public domain). Fictional B2B computer hardware company.
-- Run against a copy of crm.db (SQLite). Part 0 changes data; parts 1 to 8 only read.

-- =========================================================
-- 0. Cleaning
-- =========================================================
-- a) Product name mismatch: pipeline says 'GTXPro', products table says 'GTX Pro'.
UPDATE sales_pipeline SET product = 'GTX Pro' WHERE product = 'GTXPro';

-- b) Sector typo.
UPDATE accounts SET sector = 'technology' WHERE sector = 'technolgy';

-- c) Open deals with no account get a label so they still show up in groupings.
UPDATE sales_pipeline SET account = 'Unassigned' WHERE account IS NULL;

-- d) Lost deals carry close_value 0. Deal size below is measured on Won deals only.

-- Reusable view: one row per deal with team, product and sector attached,
-- plus cycle length for closed deals and days open (as of the last date in the data) for open deals.
DROP VIEW IF EXISTS deals;
CREATE VIEW deals AS
SELECT
  p.opportunity_id,
  p.sales_agent,
  t.manager,
  t.regional_office,
  p.product,
  pr.series,
  p.account,
  a.sector,
  p.deal_stage,
  p.engage_date,
  p.close_date,
  p.close_value,
  CASE WHEN p.deal_stage IN ('Won','Lost')
       THEN julianday(p.close_date) - julianday(p.engage_date) END AS cycle_days,
  CASE WHEN p.deal_stage = 'Engaging'
       THEN julianday('2017-12-31') - julianday(p.engage_date) END AS days_open,
  CASE WHEN p.close_date IS NOT NULL
       THEN strftime('%Y', p.close_date) || '-Q' || ((CAST(strftime('%m', p.close_date) AS INTEGER) + 2) / 3) END AS close_quarter
FROM sales_pipeline p
LEFT JOIN sales_teams t  ON t.sales_agent = p.sales_agent
LEFT JOIN products    pr ON pr.product    = p.product
LEFT JOIN accounts    a  ON a.account     = p.account;

-- =========================================================
-- 1. Win rate overall, by regional office, by manager
-- =========================================================
SELECT
  COUNT(*) FILTER (WHERE deal_stage = 'Won')  AS won,
  COUNT(*) FILTER (WHERE deal_stage = 'Lost') AS lost,
  ROUND(100.0 * COUNT(*) FILTER (WHERE deal_stage = 'Won')
        / COUNT(*) FILTER (WHERE deal_stage IN ('Won','Lost')), 1) AS win_rate_pct
FROM deals;

SELECT regional_office,
       ROUND(100.0 * SUM(deal_stage = 'Won') / COUNT(*), 1) AS win_rate_pct,
       SUM(CASE WHEN deal_stage = 'Won' THEN close_value ELSE 0 END) AS won_revenue
FROM deals
WHERE deal_stage IN ('Won','Lost')
GROUP BY regional_office
ORDER BY won_revenue DESC;

SELECT manager, regional_office,
       ROUND(100.0 * SUM(deal_stage = 'Won') / COUNT(*), 1) AS win_rate_pct,
       SUM(CASE WHEN deal_stage = 'Won' THEN close_value ELSE 0 END) AS won_revenue
FROM deals
WHERE deal_stage IN ('Won','Lost')
GROUP BY manager, regional_office
ORDER BY won_revenue DESC;

-- =========================================================
-- 2. Reps: deals, revenue, win rate, stalled deals
-- =========================================================
SELECT
  t.sales_agent,
  t.manager,
  t.regional_office,
  COUNT(d.opportunity_id) FILTER (WHERE d.deal_stage IN ('Won','Lost')) AS closed_deals,
  ROUND(100.0 * COUNT(*) FILTER (WHERE d.deal_stage = 'Won')
        / NULLIF(COUNT(*) FILTER (WHERE d.deal_stage IN ('Won','Lost')), 0), 1) AS win_rate_pct,
  COALESCE(SUM(d.close_value) FILTER (WHERE d.deal_stage = 'Won'), 0) AS won_revenue,
  COUNT(*) FILTER (WHERE d.days_open > 90) AS stalled_deals
FROM sales_teams t
LEFT JOIN deals d ON d.sales_agent = t.sales_agent
GROUP BY t.sales_agent, t.manager, t.regional_office
ORDER BY won_revenue DESC;

-- =========================================================
-- 3. Sales cycle: average days from engage to close, Won vs Lost
-- =========================================================
SELECT deal_stage,
       COUNT(*) AS deals,
       ROUND(AVG(cycle_days), 1) AS avg_cycle_days
FROM deals
WHERE deal_stage IN ('Won','Lost')
GROUP BY deal_stage;

-- =========================================================
-- 4. Where deals stall: open (Engaging) deals by age at 2017-12-31
-- =========================================================
SELECT
  CASE WHEN days_open <= 30 THEN '0-30 days'
       WHEN days_open <= 90 THEN '31-90 days'
       ELSE '90+ days' END AS age_bucket,
  COUNT(*) AS open_deals
FROM deals
WHERE deal_stage = 'Engaging'
GROUP BY age_bucket
ORDER BY MIN(days_open);

-- =========================================================
-- 5. Does a longer cycle help or hurt? Win rate by cycle length
-- =========================================================
SELECT
  CASE WHEN cycle_days <= 30 THEN '0-30 days'
       WHEN cycle_days <= 60 THEN '31-60 days'
       WHEN cycle_days <= 90 THEN '61-90 days'
       ELSE '90+ days' END AS cycle_bucket,
  COUNT(*) AS closed_deals,
  ROUND(100.0 * SUM(deal_stage = 'Won') / COUNT(*), 1) AS win_rate_pct
FROM deals
WHERE deal_stage IN ('Won','Lost')
GROUP BY cycle_bucket
ORDER BY MIN(cycle_days);

-- =========================================================
-- 6. Products: win rate and average won deal
-- =========================================================
SELECT product, series,
       ROUND(100.0 * SUM(deal_stage = 'Won') / COUNT(*), 1) AS win_rate_pct,
       SUM(CASE WHEN deal_stage = 'Won' THEN close_value ELSE 0 END) AS won_revenue,
       ROUND(AVG(CASE WHEN deal_stage = 'Won' THEN close_value END), 0) AS avg_won_deal
FROM deals
WHERE deal_stage IN ('Won','Lost')
GROUP BY product, series
ORDER BY won_revenue DESC;

-- =========================================================
-- 7. Sectors: win rate and won revenue
-- =========================================================
SELECT sector,
       ROUND(100.0 * SUM(deal_stage = 'Won') / COUNT(*), 1) AS win_rate_pct,
       SUM(CASE WHEN deal_stage = 'Won' THEN close_value ELSE 0 END) AS won_revenue
FROM deals
WHERE deal_stage IN ('Won','Lost')
GROUP BY sector
ORDER BY won_revenue DESC;

-- =========================================================
-- 8. Trend: won revenue and win rate by quarter (close date)
-- =========================================================
SELECT close_quarter,
       SUM(CASE WHEN deal_stage = 'Won' THEN close_value ELSE 0 END) AS won_revenue,
       ROUND(100.0 * SUM(deal_stage = 'Won') / COUNT(*), 1) AS win_rate_pct
FROM deals
WHERE deal_stage IN ('Won','Lost')
GROUP BY close_quarter
ORDER BY close_quarter;
