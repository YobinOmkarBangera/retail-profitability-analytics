"""Load and clean the eight raw CSVs. Every rule here is explained in docs/data_cleaning_log.md."""
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
REF_DATE = pd.Timestamp("2026-01-01")   # "today" for recency and churn
YEARS = 2                               # the data covers Jan 2024 to Dec 2025


def _read(name, date_col=None, fmt="%d-%m-%Y"):
    df = pd.read_csv(DATA / f"{name}.csv")
    if date_col:
        df[date_col] = pd.to_datetime(df[date_col], format=fmt)
    return df


def load():
    """Return a dict of cleaned tables."""
    stores = _read("stores")
    products = _read("products")
    customers = _read("customers", "signup_date")
    suppliers = _read("suppliers")
    promos = _read("promotions")
    for c in ("start_date", "end_date"):
        promos[c] = pd.to_datetime(promos[c])
    online = _read("online_orders", "order_date")
    inv = _read("inventory_snapshots", "snapshot_date")
    sales = _read("sales_transactions", "transaction_date")

    # 1. Cancelled online orders still carry sales and profit: remove them.
    cancelled = online.loc[online.cancelled_flag == 1, "order_id"]
    sales = sales[~sales.order_id.isin(cancelled)].copy()

    # 2. unit_selling_price is already net of discount, so rebuild list price and discount value.
    sales["list_price"] = sales.unit_selling_price_aed / (1 - sales.discount_rate)
    sales["discount_aed"] = (sales.list_price - sales.unit_selling_price_aed) * sales.quantity
    sales["year"] = sales.transaction_date.dt.year
    sales["below_cost"] = sales.unit_selling_price_aed < sales.unit_cost_aed

    sales = (sales
             .merge(products[["sku_id", "category", "brand_type", "is_perishable"]], on="sku_id")
             .merge(stores[["store_id", "store_name", "emirate", "selling_area_sqm"]], on="store_id"))

    # 3. Conflicting duplicate snapshots: keep the latest snapshot_id.
    inv = (inv.sort_values("snapshot_id")
              .drop_duplicates(["store_id", "sku_id", "snapshot_date"], keep="last")
              .merge(products[["sku_id", "category", "is_perishable", "unit_cost_aed"]], on="sku_id"))

    # 4. Contribution per delivered online order (gross profit less delivery and picking).
    gp = sales.dropna(subset=["order_id"]).groupby("order_id").gross_profit_aed.sum()
    online = online[online.cancelled_flag == 0].copy()
    online["gp"] = online.order_id.map(gp)
    online["fulfilment"] = online.delivery_cost_aed + online.picking_cost_aed
    online["contribution"] = online.gp - online.fulfilment

    return dict(stores=stores, products=products, customers=customers, suppliers=suppliers,
                promos=promos, online=online, inv=inv, sales=sales)


def campaign_match(sales, promos):
    """True where a discounted sale falls inside a live campaign for its category.

    The promotion_id on sales lines is unreliable, so match on date window + category instead.
    """
    hit = pd.Series(False, index=sales.index)
    for p in promos.itertuples():
        hit |= ((sales.category == p.target_category)
                & sales.transaction_date.between(p.start_date, p.end_date))
    return hit


def customer_table(sales):
    """One row per customer: value, visits, breadth, recency, channel and segment."""
    c = sales.groupby("customer_id").agg(
        visits=("transaction_id", "count"), first=("transaction_date", "min"),
        last=("transaction_date", "max"), categories=("category", "nunique"),
        in_store=("channel", lambda s: (s == "In-Store").any()),
        online=("channel", lambda s: (s == "Online").any()),
        gp=("gross_profit_aed", "sum"))
    c["recency"] = (REF_DATE - c["last"]).dt.days
    c["churned"] = c.recency > 180

    p60, p80 = c.gp.quantile([.6, .8])
    c["segment"] = np.select(
        [c.churned & (c.gp >= p60), c.churned,
         (REF_DATE - c["first"]).dt.days <= 180,
         (c.gp >= p80) & (c.visits >= c.visits.quantile(.8)), c.gp >= p60],
        ["At-risk high-value", "Lapsed", "New", "Champions", "Loyal high-value"], "Core")
    return c
