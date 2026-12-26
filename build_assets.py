"""Build README, SQL, DAX, docs and dashboard from outputs/metrics.json."""
import json
from pathlib import Path

ROOT = Path(__file__).parent
m = json.loads((ROOT / "outputs/metrics.json").read_text())
k = m["kpi"]
GH = "https://github.com/pranshushrivastava10/Awesome_Chocolates_Sales"
LIVE = "https://pranshushrivastava10.github.io/Awesome_Chocolates_Sales/dashboard/"


def money(v):
    return f"${v/1e6:.2f}M" if abs(v) >= 1e6 else f"${v:,.0f}"


def table(rows, cols, labels):
    head = "| " + " | ".join(labels) + " |\n|" + "---|" * len(cols) + "\n"
    out = []
    for r in rows:
        cells = []
        for c in cols:
            v = r[c]
            cells.append(money(v) if c in ("revenue", "profit")
                         else f"{v:.1f}%" if "pct" in c
                         else f"{v:,.0f}" if isinstance(v, (int, float))
                         else str(v))
        out.append("| " + " | ".join(cells) + " |")
    return head + "\n".join(out)


top_prod = m["by_product"][:5]
bot_prod = m["by_product"][-3:]
readme = f"""# Awesome Chocolates Sales Analytics 🍫

Sales performance analysis for **Awesome Chocolates** — revenue, profit,
products, countries, teams and salespeople — rebuilt as a full analytics
project: Python + SQL + Power BI (DAX) + an interactive plain-English
dashboard.

**Live dashboard:** {LIVE}
**Repo:** {GH}
**Power BI file:** `Data_Analysis_Awesome_Chocolates.pbix` (3 pages:
Sales_Distribution, Sales_Performance, Trend_and_Forecast)

## Headline numbers ({k['start']} to {k['end']})
- **Revenue {money(k['revenue'])}** from **{k['shipments']:,} shipments**,
  **{k['boxes']/1e6:.2f}M boxes**, {k['customers']/1e6:.2f}M customers
- **Profit {money(k['profit'])}** ({k['margin_pct']:.1f}% margin on product
  cost only — see caveats), revenue per box **${k['revenue_per_box']:.2f}**
- Average shipment **${k['avg_shipment_value']:,.0f}**;
  **{k['low_box_share_pct']:.1f}%** of shipments are low-box (<50 boxes)
- {k['products']} products · {k['countries']} countries ·
  {k['salespeople']} salespeople

## Key findings
1. **Bars drive the business** — {m['by_category'][0]['revenue_share_pct']:.0f}%
   of revenue, but **Other** category has the best margin
   ({[c for c in m['by_category'] if c['Category']=='Other'][0]['margin_pct']:.0f}%).
2. **No country dominates** — revenue is spread almost evenly
   ({m['by_country'][-1]['revenue_share_pct']:.1f}%–{m['by_country'][0]['revenue_share_pct']:.1f}%
   per country); APAC is {m['by_region'][0]['revenue_share_pct']:.0f}% only
   because it has 3 of the 6 countries.
3. **Top product:** {top_prod[0]['Product']} ({money(top_prod[0]['revenue'])});
   weakest: {bot_prod[-1]['Product']} ({money(bot_prod[-1]['revenue'])}).
   The gap is small — the portfolio is balanced, not dependent on one SKU.
4. **Almond Choco margin warning:** high revenue but only
   {[p for p in m['by_product'] if p['Product']=='Almond Choco'][0]['margin_pct']:.0f}%
   margin vs ~{k['margin_pct']:.0f}% average — its cost per box is far above
   peers. Price or sourcing review candidate.
5. **Top salesperson:** {m['by_salesperson'][0]['Salesperson']}
   ({money(m['by_salesperson'][0]['revenue'])}); top team
   **{m['by_team'][0]['Team']}** ({money(m['by_team'][0]['revenue'])}).
   4 salespeople have no team assigned in the data
   ({money([t for t in m['by_team'] if not t['Team']][0]['revenue'])} unattributed).
6. **Jan 2022 spike is a data anomaly** — shipments nearly double
   (888 vs ~500/month) then drop below trend. Flagged, not celebrated:
   likely a merged/duplicated extract. Forecasts use trend + seasonality
   with wide intervals.

### Top products
{table(top_prod, ['Product','revenue','profit','margin_pct','revenue_share_pct'],
       ['Product','Revenue','Profit','Margin','Share'])}

### Revenue by country
{table(m['by_country'], ['Geo','revenue','margin_pct','revenue_share_pct','shipments'],
       ['Country','Revenue','Margin','Share','Shipments'])}

### Top salespeople
{table(m['by_salesperson'][:5], ['Salesperson','revenue','margin_pct','shipments'],
       ['Salesperson','Revenue','Margin','Shipments'])}

## Data & caveats
- Source: Chandoo.org Awesome Chocolates sample database
  (`data/awesome-chocolates-data.sql`): sales, people, products, geo.
- Profit = Amount − Boxes × Cost_per_box. It excludes logistics, salaries
  and overheads, so margin % is a product-cost margin, not net profit.
- Jan 2022 volume spike and 4 missing team assignments are data-quality
  issues documented in `docs/data_quality.md`.

## Repo map
- `dashboard/index.html` — interactive plain-English dashboard (GitHub Pages)
- `src/analysis.py` — reproducible pipeline: parse SQL dump → KPIs, rankings,
  forecast, charts (`outputs/metrics.json`)
- `sql/analysis_queries.sql` — the same questions in SQL
- `powerbi/dax_measures.md` — DAX measures + model notes for the .pbix
- `Data_Analysis_Awesome_Chocolates.pbix` — original Power BI report
- `outputs/` — monthly/product/country/team/salesperson tables, SVG charts

## Run it
```bash
pip install pandas numpy matplotlib
python src/analysis.py
```
"""
(ROOT / "README.md").write_text(readme)

(ROOT / "sql/analysis_queries.sql").write_text("""-- Awesome Chocolates: analysis questions in SQL (MySQL / SQL Server style)
-- Tables: sales(SPID, GeoID, PID, SaleDate, Amount, Customers, Boxes)
--         people(SPID, Salesperson, Team, Location)
--         products(PID, Product, Category, Size, Cost_per_box)
--         geo(GeoID, Geo, Region)

-- 1. Headline KPIs
SELECT COUNT(*) AS shipments, SUM(Amount) AS revenue, SUM(Boxes) AS boxes,
       SUM(Customers) AS customers,
       SUM(Amount) / SUM(Boxes) AS revenue_per_box,
       AVG(Amount) AS avg_shipment_value
FROM sales;

-- 2. Profit and margin (product cost only)
SELECT SUM(s.Amount) AS revenue,
       SUM(s.Amount - s.Boxes * p.Cost_per_box) AS profit,
       SUM(s.Amount - s.Boxes * p.Cost_per_box) / SUM(s.Amount) * 100
           AS margin_pct
FROM sales s JOIN products p ON p.PID = s.PID;

-- 3. Monthly trend with MoM growth
SELECT DATE_FORMAT(SaleDate, '%Y-%m') AS month, SUM(Amount) AS revenue,
       SUM(Boxes) AS boxes, COUNT(*) AS shipments,
       SUM(Amount) / LAG(SUM(Amount)) OVER (ORDER BY DATE_FORMAT(SaleDate,'%Y-%m'))
           - 1 AS mom_growth
FROM sales GROUP BY month ORDER BY month;

-- 4. Top products by revenue, with margin
SELECT p.Product, p.Category, SUM(s.Amount) AS revenue,
       SUM(s.Amount - s.Boxes * p.Cost_per_box) / SUM(s.Amount) * 100
           AS margin_pct
FROM sales s JOIN products p ON p.PID = s.PID
GROUP BY p.Product, p.Category ORDER BY revenue DESC;

-- 5. Revenue by country / region
SELECT g.Region, g.Geo, SUM(s.Amount) AS revenue, COUNT(*) AS shipments
FROM sales s JOIN geo g ON g.GeoID = s.GeoID
GROUP BY g.Region, g.Geo ORDER BY revenue DESC;

-- 6. Salesperson and team leaderboard
SELECT pe.Team, pe.Salesperson, SUM(s.Amount) AS revenue,
       SUM(s.Boxes) AS boxes, COUNT(*) AS shipments,
       SUM(s.Amount) / SUM(s.Boxes) AS amount_per_box
FROM sales s JOIN people pe ON pe.SPID = s.SPID
GROUP BY pe.Team, pe.Salesperson ORDER BY revenue DESC;

-- 7. Low-box shipments (<50 boxes): share and value
SELECT COUNT(*) AS low_box_shipments,
       COUNT(*) * 100.0 / (SELECT COUNT(*) FROM sales) AS low_box_share_pct,
       SUM(Amount) AS low_box_revenue
FROM sales WHERE Boxes < 50;

-- 8. Data-quality checks: missing teams, monthly volume anomalies
SELECT Salesperson FROM people WHERE Team IS NULL OR Team = '';
SELECT DATE_FORMAT(SaleDate,'%Y-%m') AS month, COUNT(*) AS shipments
FROM sales GROUP BY month ORDER BY shipments DESC;
""")

(ROOT / "powerbi/dax_measures.md").write_text(f"""# Power BI model & DAX — Awesome Chocolates

Existing report: `Data_Analysis_Awesome_Chocolates.pbix`
Pages: **Sales_Distribution** (revenue by geography/team, KPI cards, map),
**Sales_Performance** (salesperson table, category & country charts, team
slicer), **Trend_and_Forecast** (monthly trend + forecast lines).

## Star schema
- Fact: `sales` (SPID, GeoID, PID, SaleDate, Amount, Customers, Boxes)
- Dimensions: `people`, `products`, `geo` (locations), Date table on SaleDate
- Relationships: single-direction dimension → fact

## Measures (existing + recommended additions)
```dax
Total Amount = SUM ( sales[Amount] )
Total Boxes = SUM ( sales[Boxes] )
Total Customers = SUM ( sales[Customers] )
Amount per Box = DIVIDE ( [Total Amount], [Total Boxes] )
Shipments = COUNTROWS ( sales )
Avg Shipment Value = DIVIDE ( [Total Amount], [Shipments] )

Product Cost = SUMX ( sales, sales[Boxes] * RELATED ( products[Cost_per_box] ) )
Profit = [Total Amount] - [Product Cost]
Margin % = DIVIDE ( [Profit], [Total Amount] )

Low-Box Shipments = CALCULATE ( [Shipments], sales[Boxes] < 50 )
Low-Box % = DIVIDE ( [Low-Box Shipments], [Shipments] )

Revenue MoM % =
VAR Prev = CALCULATE ( [Total Amount], DATEADD ( 'Date'[Date], -1, MONTH ) )
RETURN DIVIDE ( [Total Amount], Prev ) - 1

Revenue Share % =
DIVIDE ( [Total Amount],
         CALCULATE ( [Total Amount], ALLSELECTED ( products[Product] ) ) )
```

## Improvement notes for the report
- Add Margin % and Low-Box % cards next to revenue (profit quality, not
  just sales volume); Almond Choco margin outlier deserves a callout.
- Add a data-quality footnote: Jan 2022 shipment spike, 4 salespeople
  with no team ({money([t for t in m['by_team'] if not t['Team']][0]['revenue'])}
  unattributed revenue).
- Keep the plain-English dashboard ({LIVE}) linked from the report's
  landing page for non-technical readers.
""")

(ROOT / "docs/data_quality.md").write_text(f"""# Data quality notes

- **Jan 2022 spike:** 888 shipments vs ~450–540 in surrounding months,
  revenue {money([x for x in m['monthly'] if x['Month'].startswith('2022-01')][0]['revenue'])}.
  Feb–Mar 2022 then fall below trend. Treat as a likely merged/duplicated
  extract; do not use Jan 2022 alone for targets or incentives.
- **Missing teams:** Rafaelita Blaksland, Jehu Rudeforth, Ches Bonnell and
  Mallorie Waber have blank Team; their combined revenue
  ({money([t for t in m['by_team'] if not t['Team']][0]['revenue'])}) is
  unattributed in team views.
- **Margin definition:** Profit uses product Cost_per_box only. The
  ~{k['margin_pct']:.0f}% margin excludes logistics, salaries, marketing
  and overheads — it is not net profit.
- **Almond Choco cost outlier:** margin
  {[p for p in m['by_product'] if p['Product']=='Almond Choco'][0]['margin_pct']:.0f}%
  vs ~{k['margin_pct']:.0f}% average; verify its Cost_per_box before acting.
- Names with apostrophes (O'Kielt, O'Brien) are escaped in the SQL dump;
  the parser normalises them.
""")

(ROOT / ".gitignore").write_text("__pycache__/\n*.pyc\ndata/sales_fact.csv\n")
print("README, SQL, DAX, docs written")
