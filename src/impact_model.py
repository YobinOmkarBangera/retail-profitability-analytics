"""Size each recommendation in annual gross profit, under three sets of assumptions."""
from pathlib import Path

import pandas as pd

from data_prep import YEARS, customer_table, load

OUT = Path(__file__).resolve().parents[1] / "results"

# Judgement inputs. Anything not listed here is measured from the data.
BASE = dict(
    discount_cap=.10, cap_realised=.50,          # half the saving kept after exceptions
    winback_share=.25, winback_cost=25,          # AED per at-risk customer contacted
    stockout_target=.055, walk_away=.50,         # share of shoppers lost at a stockout
    breadth_share=.10,                           # 3-4 category shoppers moving up a band
    small_fee=15, small_stay=.70, express_fee=10, express_take=.70,
    omni_share=.15, omni_causal=.50,             # halved for selection bias
    pl_shift=.03)                                # share of sales moved to private label
SCENARIOS = {
    "Conservative": {**BASE, "cap_realised": .25, "winback_share": .125, "stockout_target": .068,
                     "breadth_share": .05, "small_stay": .35, "express_take": .35,
                     "omni_share": .075, "pl_shift": .015},
    "Base": BASE,
    "Upside": {**BASE, "cap_realised": .70, "winback_share": .35, "stockout_target": .045,
               "breadth_share": .15, "small_stay": .85, "express_take": .85,
               "omni_share": .20, "pl_shift": .05},
}
EFFORT = {"Cap discounts at 10%": "Low", "Win back at-risk shoppers": "Low",
          "Demand-driven replenishment": "High", "Grow basket breadth": "Medium",
          "Online basket and express fees": "Low", "Convert to omnichannel": "Medium",
          "Grow private label share": "Medium"}


def measured(d):
    """Everything the model needs from the data."""
    s, online, inv = d["sales"], d["online"], d["inv"]
    c = customer_table(s)
    odds = inv.stockout_flag.mean()
    deep = s[s.is_return == 0]
    pl = s.brand_type == "Carrefour Private Label"
    gm = lambda x: x.gross_profit_aed.sum() / x.net_sales_aed.sum()
    band = lambda lo, hi: c[c.categories.between(lo, hi)]
    risk = c[c.segment == "At-risk high-value"]
    small = online.order_value_aed.between(0, 100, inclusive="left")
    omni, store_only = c[c.in_store & c.online], c[c.in_store & ~c.online]
    return dict(
        sales=s.net_sales_aed.sum() / YEARS, gp=s.gross_profit_aed.sum() / YEARS, gm=gm(s),
        deep=deep, stockout=odds, risk_n=len(risk), risk_gp=risk.gp.sum() / YEARS,
        narrow_n=len(band(3, 4)), breadth_gap=(band(5, 6).gp.mean() - band(3, 4).gp.mean()) / YEARS,
        small_orders=small.sum() / YEARS, express=(online.delivery_type == "Express").sum() / YEARS,
        store_only_n=len(store_only), omni_gap=(omni.gp.mean() - store_only.gp.mean()) / YEARS,
        pl_gap=gm(s[pl]) - gm(s[~pl]))


def impact(m, a):
    over = (m["deep"].discount_rate - a["discount_cap"]).clip(lower=0)
    saving = (over * m["deep"].list_price * m["deep"].quantity).sum() / YEARS
    lost = lambda r: r / (1 - r)
    return {
        "Cap discounts at 10%": saving * a["cap_realised"],
        "Win back at-risk shoppers": m["risk_gp"] * a["winback_share"] - m["risk_n"] * a["winback_cost"],
        "Demand-driven replenishment":
            m["sales"] * (lost(m["stockout"]) - lost(a["stockout_target"])) * a["walk_away"] * m["gm"],
        "Grow basket breadth": m["narrow_n"] * a["breadth_share"] * m["breadth_gap"],
        "Online basket and express fees": m["small_orders"] * a["small_stay"] * a["small_fee"]
            + m["express"] * a["express_take"] * a["express_fee"],
        "Convert to omnichannel": m["store_only_n"] * a["omni_share"] * m["omni_gap"] * a["omni_causal"],
        "Grow private label share": m["sales"] * a["pl_shift"] * m["pl_gap"]}


def main():
    m = measured(load())
    t = pd.DataFrame({k: impact(m, a) for k, a in SCENARIOS.items()})
    t.insert(0, "Effort", pd.Series(EFFORT))
    OUT.mkdir(exist_ok=True)
    t.round(0).to_csv(OUT / "impact_model.csv", index_label="Move")
    print(t.round(0).to_string())
    for k in SCENARIOS:
        print(f"{k:13} AED {t[k].sum()/1e3:,.0f}k a year = {t[k].sum()/m['gp']:+.1%} of gross profit")
    print(f"Low-effort share of base case: {t.loc[t.Effort == 'Low', 'Base'].sum()/t.Base.sum():.0%}")
    return t


if __name__ == "__main__":
    main()
