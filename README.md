# Awesome Chocolates Sales Analytics 🍫

Sales performance analysis for **Awesome Chocolates** — revenue, profit,
products, countries, teams and salespeople — rebuilt as a full analytics
project: Python + SQL + Power BI (DAX) + an interactive plain-English
dashboard.

**Live dashboard:** https://pranshushrivastava10.github.io/Awesome_Chocolates_Sales/dashboard/
**Repo:** https://github.com/pranshushrivastava10/Awesome_Chocolates_Sales
**Power BI file:** `Data_Analysis_Awesome_Chocolates.pbix` (3 pages:
Sales_Distribution, Sales_Performance, Trend_and_Forecast)

## Headline numbers (2021-01-01 to 2022-03-31)
- **Revenue $43.56M** from **7,617 shipments**,
  **2.90M boxes**, 1.23M customers
- **Profit $33.90M** (77.8% margin on product
  cost only — see caveats), revenue per box **$15.01**
- Average shipment **$5,719**;
  **9.6%** of shipments are low-box (<50 boxes)
- 22 products · 6 countries ·
  25 salespeople

## Key findings
1. **Bars drive the business** — 50%
   of revenue, but **Other** category has the best margin
   (85%).
2. **No country dominates** — revenue is spread almost evenly
   (16.1%–17.1%
   per country); APAC is 51% only
   because it has 3 of the 6 countries.
3. **Top product:** After Nines ($2.11M);
   weakest: Mint Chip Choco ($1.87M).
   The gap is small — the portfolio is balanced, not dependent on one SKU.
4. **Almond Choco margin warning:** high revenue but only
   38%
   margin vs ~78% average — its cost per box is far above
   peers. Price or sourcing review candidate.
5. **Top salesperson:** Wilone OKielt
   ($1.91M); top team
   **Delish** ($13.85M).
   4 salespeople have no team assigned in the data
   ($6.91M unattributed).
6. **Jan 2022 spike is a data anomaly** — shipments nearly double
   (888 vs ~500/month) then drop below trend. Flagged, not celebrated:
   likely a merged/duplicated extract. Forecasts use trend + seasonality
   with wide intervals.

### Top products
| Product | Revenue | Profit | Margin | Share |
|---|---|---|---|---|
| After Nines | $2.11M | $1.70M | 80.5% | 4.8% |
| Raspberry Choco | $2.09M | $1.60M | 76.5% | 4.8% |
| Almond Choco | $2.06M | $783,176 | 38.1% | 4.7% |
| 99% Dark & Pure | $2.02M | $1.69M | 83.4% | 4.6% |
| Organic Choco Syrup | $2.02M | $1.75M | 86.9% | 4.6% |

### Revenue by country
| Country | Revenue | Margin | Share | Shipments |
|---|---|---|---|---|
| New Zealand | $7.44M | 77.3% | 17.1% | 1,292 |
| Canada | $7.35M | 78.2% | 16.9% | 1,293 |
| India | $7.31M | 77.9% | 16.8% | 1,261 |
| Australia | $7.26M | 77.6% | 16.7% | 1,262 |
| UK | $7.19M | 78.0% | 16.5% | 1,267 |
| USA | $7.01M | 78.0% | 16.1% | 1,242 |

### Top salespeople
| Salesperson | Revenue | Margin | Shipments |
|---|---|---|---|
| Wilone OKielt | $1.91M | 77.7% | 308 |
| Gunar Cockshoot | $1.90M | 77.5% | 315 |
| Roddy Speechley | $1.89M | 79.1% | 310 |
| Madelene Upcott | $1.86M | 77.1% | 312 |
| Karlen McCaffrey | $1.84M | 77.7% | 308 |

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
