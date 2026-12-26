"""Awesome Chocolates sales analysis.

Source data: Chandoo.org "Awesome Chocolates" sample database
(geo / people / products / sales), data/awesome-chocolates-data.sql.
Parses the MySQL dump, builds a star-schema fact table, computes KPIs,
profitability (Amount - Boxes*Cost_per_box), trends, rankings and a
simple monthly revenue forecast, and writes outputs + SVG charts.
"""
import ast
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)


def parse_sql_dump(path):
    sql = Path(path).read_text().replace("\\'", "''")
    tables = {}
    for name, cols in re.findall(r"CREATE TABLE `(\w+)` \((.*?)\) ENGINE",
                                 sql, re.S):
        columns = re.findall(r"^\s*`(\w+)`\s+\w+", cols, re.M)
        rows = []
        for insert in re.findall(
                rf"INSERT INTO `{name}` VALUES (.*?);\n", sql, re.S):
            # tuples like ('G1','India','APAC'),(...)
            for tup in re.findall(r"\((?:[^()']|'[^']*')*\)", insert):
                rows.append(ast.literal_eval(tup.replace("NULL", "None")))
        tables[name] = pd.DataFrame(rows, columns=columns)
    return tables


def main():
    t = parse_sql_dump(ROOT / "data/awesome-chocolates-data.sql")
    sales, people, products, geo = t["sales"], t["people"], t["products"], t["geo"]
    sales["SaleDate"] = pd.to_datetime(sales.SaleDate)
    for c in ["Amount", "Customers", "Boxes"]:
        sales[c] = pd.to_numeric(sales[c])
    products["Cost_per_box"] = pd.to_numeric(products.Cost_per_box)

    df = (sales.merge(people, on="SPID").merge(products, on="PID")
          .merge(geo, on="GeoID"))
    df["Cost"] = df.Boxes * df.Cost_per_box
    df["Profit"] = df.Amount - df.Cost
    df["Month"] = df.SaleDate.dt.to_period("M").dt.to_timestamp()
    df.to_csv(ROOT / "data/sales_fact.csv", index=False)

    kpi = {
        "shipments": int(len(df)),
        "start": str(df.SaleDate.min().date()),
        "end": str(df.SaleDate.max().date()),
        "revenue": float(df.Amount.sum()),
        "profit": float(df.Profit.sum()),
        "margin_pct": float(df.Profit.sum() / df.Amount.sum() * 100),
        "boxes": int(df.Boxes.sum()),
        "customers": int(df.Customers.sum()),
        "avg_shipment_value": float(df.Amount.mean()),
        "revenue_per_box": float(df.Amount.sum() / df.Boxes.sum()),
        "low_box_shipments_lt50": int((df.Boxes < 50).sum()),
        "low_box_share_pct": float((df.Boxes < 50).mean() * 100),
        "salespeople": int(df.SPID.nunique()),
        "products": int(df.PID.nunique()),
        "countries": int(df.Geo.nunique()),
    }

    def agg(by):
        g = df.groupby(by).agg(revenue=("Amount", "sum"),
                               profit=("Profit", "sum"),
                               boxes=("Boxes", "sum"),
                               shipments=("Amount", "size"),
                               customers=("Customers", "sum"))
        g["margin_pct"] = g.profit / g.revenue * 100
        g["revenue_share_pct"] = g.revenue / g.revenue.sum() * 100
        return g.sort_values("revenue", ascending=False)

    monthly = df.groupby("Month").agg(revenue=("Amount", "sum"),
                                      profit=("Profit", "sum"),
                                      boxes=("Boxes", "sum"),
                                      shipments=("Amount", "size"))
    monthly["margin_pct"] = monthly.profit / monthly.revenue * 100
    monthly["rev_mom_pct"] = monthly.revenue.pct_change() * 100
    monthly["rev_3m_avg"] = monthly.revenue.rolling(3).mean()

    # Simple forecast: linear trend + month-of-year seasonality (OLS dummies)
    m = monthly.reset_index()
    m["t"] = np.arange(len(m))
    X = pd.get_dummies(m.Month.dt.month, prefix="m", drop_first=True).astype(float)
    X.insert(0, "t", m.t)
    X.insert(0, "const", 1.0)
    beta, *_ = np.linalg.lstsq(X.values, m.revenue.values, rcond=None)
    fitted = X.values @ beta
    resid_std = float(np.std(m.revenue.values - fitted))
    future_months = pd.date_range(m.Month.iloc[-1] + pd.offsets.MonthBegin(1),
                                  periods=6, freq="MS")
    rows = []
    for i, fm in enumerate(future_months):
        row = {"const": 1.0, "t": len(m) + i}
        for c in X.columns[2:]:
            row[c] = 1.0 if c == f"m_{fm.month}" else 0.0
        pred = float(np.dot([row[c] for c in X.columns], beta))
        rows.append({"month": str(fm.date()), "forecast_revenue": pred,
                     "lower_95": pred - 1.96 * resid_std,
                     "upper_95": pred + 1.96 * resid_std})
    forecast = pd.DataFrame(rows)

    groups = {name: agg(col) for name, col in [
        ("by_product", "Product"), ("by_category", "Category"),
        ("by_country", "Geo"), ("by_region", "Region"),
        ("by_salesperson", "Salesperson"), ("by_team", "Team"),
        ("by_size", "Size")]}
    for name, g in groups.items():
        g.round(2).to_csv(OUT / f"{name}.csv")
    monthly.round(2).to_csv(OUT / "monthly.csv")
    forecast.round(2).to_csv(OUT / "forecast_6m.csv", index=False)

    result = {"kpi": kpi,
              "monthly": monthly.reset_index().assign(
                  Month=lambda d: d.Month.astype(str)).round(2).to_dict("records"),
              "forecast_6m": forecast.round(2).to_dict("records"),
              **{name: g.reset_index().round(2).to_dict("records")
                 for name, g in groups.items()}}
    (OUT / "metrics.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(kpi, indent=2))
    for name, g in groups.items():
        print(f"\n{name}\n", g.round(1).head(8).to_string())
    print("\nmonthly\n", monthly.round(1).to_string())
    print("\nforecast\n", forecast.round(0).to_string(index=False))

    plt.rcParams.update({"figure.figsize": (10, 4.6),
                         "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots()
    ax.plot(monthly.index, monthly.revenue / 1000, marker="o", label="Revenue $k")
    ax.plot(monthly.index, monthly.rev_3m_avg / 1000, label="3-month average")
    ax.plot(pd.to_datetime(forecast.month), forecast.forecast_revenue / 1000,
            "--", marker="o", label="6-month forecast")
    ax.fill_between(pd.to_datetime(forecast.month), forecast.lower_95 / 1000,
                    forecast.upper_95 / 1000, alpha=0.2)
    ax.legend(); ax.set_title("Monthly revenue, trend and 6-month forecast")
    ax.set_ylabel("$000s"); fig.tight_layout()
    fig.savefig(OUT / "monthly_revenue_forecast.svg"); plt.close(fig)

    for name, title in [("by_product", "Revenue by product"),
                        ("by_country", "Revenue by country"),
                        ("by_salesperson", "Revenue by salesperson (top 10)")]:
        g = groups[name].head(10).iloc[::-1]
        fig, ax = plt.subplots()
        ax.barh(g.index, g.revenue / 1000)
        ax.set_title(title); ax.set_xlabel("Revenue $000s")
        fig.tight_layout(); fig.savefig(OUT / f"{name}.svg"); plt.close(fig)

    fig, ax = plt.subplots()
    g = groups["by_category"]
    ax.bar(g.index, g.margin_pct)
    ax.set_title("Profit margin % by category"); ax.set_ylabel("%")
    fig.tight_layout(); fig.savefig(OUT / "margin_by_category.svg")
    plt.close(fig)
    print("\nSaved outputs to", OUT)


if __name__ == "__main__":
    main()
