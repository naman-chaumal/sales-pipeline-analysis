-- Project 1: Where B2B deals stall
-- Data: Maven Analytics, CRM Sales Opportunities (public domain). Fictional B2B computer hardware company.
-- Database: crm.db (SQLite). Tables: sales_pipeline (8,800 deals), sales_teams (35 agents),
--           accounts (85 companies), products (7 products).
-- Pipeline stages: Prospecting > Engaging > Won / Lost. Deals engaged Oct 2016 to Dec 2017.
-- Write each query under its question.

-- 0. Clean-up before analysis
--    a) sales_pipeline spells one product 'GTXPro'; products has 'GTX Pro'. Fix it so the join works.
--    b) accounts has the sector 'technolgy'. Fix the spelling.
--    c) 1,425 open deals (Engaging or Prospecting) have no account. Decide how to label them, e.g. 'Unassigned'.
--    d) Lost deals have close_value 0, and open deals have no close_value. Keep that in mind when averaging deal size.


-- 1. Win rate: what share of closed deals (Won + Lost) did we win overall,
--    and how does that change by regional office and by manager?


-- 2. Reps: which sales agents won the most deals and the most revenue,
--    and which agents have the lowest win rate? (5 agents in sales_teams have no deals at all.)


-- 3. Sales cycle: how many days from engage_date to close_date on average,
--    and do won deals take longer or shorter than lost ones?


-- 4. Where deals stall: how many deals are still Engaging, and how long had each been open
--    by the last date in the data (2017-12-31)? Group them into 0-30, 31-90 and 90+ days.


-- 5. Does a longer cycle help or hurt? Group closed deals by cycle length (0-30, 31-60, 61-90, 90+ days)
--    and compare win rates.


-- 6. Products: which products have the best win rate and the highest average won deal size?


-- 7. Sectors: which account sectors have the best win rate and bring in the most won revenue?


-- 8. Trend: how did won revenue and win rate change quarter to quarter in 2017?
