"""Answer the five business questions. Prints headline figures and saves tables to results/."""
from pathlib import Path

import pandas as pd

from data_prep import YEARS, campaign_match, customer_table, load

OUT = Path(__file__).resolve().parents[1] / "results"
PROMO_LIFT = 1.16   # volume lift measured in the data, the same at every discount depth


def margin(df):
    return df.gross_profit_aed.sum() / df.net_sales_aed.sum()


def stores(sales):
    t = sales.groupby(["store_name", "emirate"]).agg(
        area_sqm=("selling_area_sqm", "first"), gp=("gross_profit_aed", "sum")).reset_index()
    t["gp_per_year"] = t.gp / YEARS
    t["gp_per_sqm_year"] = t.gp_per_year / t.area_sqm
    return t.drop(columns="gp").sort_values("gp_per_sqm_year", ascending=False)


def segments(cust):
    t = cust.groupby("segment").agg(customers=("gp", "size"), gp_per_year=("gp", "sum"))
    t["gp_per_year"] /= YEARS
    t["customer_share"] = t.customers / t.customers.sum()
    t["gp_share"] = t.gp_per_year / t.gp_per_year.sum()
    return t.sort_values("gp_per_year", ascending=False)


def breadth(cust):
    band = pd.cut(cust.categories, [0, 2, 4, 6, 12], labels=["1-2", "3-4", "5-6", "7+"])
    t = cust.groupby(band, observed=True).agg(
        customers=("gp", "size"), gp_per_year=("gp", "mean"), churn=("churned", "mean"))
    t["gp_per_year"] /= YEARS
    return t


def promotions(sales):
    """Incremental GP = actual GP minus GP on the un-promoted volume at list price."""
    p = sales[(sales.promotion_applied == 1) & (sales.is_return == 0)].copy()
    baseline = p.quantity / PROMO_LIFT * (p.list_price - p.unit_cost_aed)
    p["incremental_gp"] = p.gross_profit_aed - baseline
    return p.groupby("discount_rate").agg(
        lines=("incremental_gp", "size"), avg_quantity=("quantity", "mean"),
        discount=("discount_aed", "sum"), incremental_gp=("incremental_gp", "sum"),
        below_cost_share=("below_cost", "mean"))


def stockouts(inv):
    pos = pd.cut(inv.on_hand_units / inv.reorder_point_units, [-1, .5, 1, 2, 3, 1e9],
                 right=False, labels=["<0.5x", "0.5-1x", "1-2x", "2-3x", ">3x"])
    return inv.groupby(pos, observed=True).stockout_flag.agg(rate="mean", snapshots="size")


def baskets(online):
    o = online[online.order_value_aed > 0]   # returned orders have a negative value
    band = pd.cut(o.order_value_aed, [0, 50, 100, 150, 200, 300, 500, 1e9], right=False,
                  labels=["<50", "50-100", "100-150", "150-200", "200-300", "300-500", "500+"])
    return o.groupby(band, observed=True).contribution.agg(
        orders="size", avg_contribution="mean", loss_making=lambda s: (s < 0).mean())


def main():
    d = load()
    s, inv, online = d["sales"], d["inv"], d["online"]
    cust = customer_table(s)
    tables = dict(stores=stores(s), segments=segments(cust), breadth=breadth(cust),
                  promotions=promotions(s), stockouts=stockouts(inv), baskets=baskets(online))
    OUT.mkdir(exist_ok=True)
    for name, t in tables.items():
        t.round(4).to_csv(OUT / f"{name}.csv", index=name != "stores")

    promo, full = s[s.promotion_applied == 1], s[s.promotion_applied == 0]
    sales_year = s.groupby("year").net_sales_aed.sum()
    risk = tables["segments"].loc["At-risk high-value"]
    excess = (inv.on_hand_units - 3 * inv.reorder_point_units).clip(lower=0)
    excess_value = (excess / inv.on_hand_units.where(inv.on_hand_units > 0) * inv.inventory_value_aed).sum()
    pt = tables["promotions"]

    print(f"Net sales (2 yrs)            AED {s.net_sales_aed.sum()/1e6:.2f}M")
    print(f"Gross profit (2 yrs)         AED {s.gross_profit_aed.sum()/1e6:.2f}M ({margin(s):.1%} margin)")
    print(f"Sales growth 2025 vs 2024    {sales_year[2025]/sales_year[2024]-1:+.1%}")
    print(f"GP per sqm, best vs worst    {tables['stores'].gp_per_sqm_year.max():.0f} vs {tables['stores'].gp_per_sqm_year.min():.0f}")
    print(f"At-risk high-value shoppers  {risk.customers:,.0f} (AED {risk.gp_per_year/1e3:.0f}k GP a year)")
    print(f"Promo vs full-price margin   {margin(promo):.1%} vs {margin(full):.1%}")
    print(f"Incremental GP from promos   AED {pt.incremental_gp.sum()/1e6:.2f}M on AED {pt.discount.sum()/1e6:.2f}M discount "
          f"({pt.incremental_gp.sum()/pt.discount.sum():+.2f} per AED 1)")
    print(f"Discounts with no campaign   {1-campaign_match(promo, d['promos']).mean():.0%}")
    print(f"Stockout rate                {inv.stockout_flag.mean():.1%}")
    print(f"Excess stock (>3x reorder)   {excess_value/inv.inventory_value_aed.sum():.0%} of inventory value")
    print(f"Loss-making online orders    {(online.contribution < 0).mean():.0%}")


if __name__ == "__main__":
    main()
