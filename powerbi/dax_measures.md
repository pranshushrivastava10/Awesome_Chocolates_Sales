# Power BI model & DAX — Awesome Chocolates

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
  with no team ($6.91M
  unattributed revenue).
- Keep the plain-English dashboard (https://pranshushrivastava10.github.io/Awesome_Chocolates_Sales/dashboard/) linked from the report's
  landing page for non-technical readers.
