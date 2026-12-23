"""Draw the README charts from the tables in results/."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BLUE, RED, INK, MUTED, GRID = "#257de0", "#d2453b", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "sans-serif", "font.size": 13, "text.color": INK,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": INK})


def read(name, **kw):
    return pd.read_csv(ROOT / "results" / f"{name}.csv", **kw)


def draw(file, labels, values, fmt, title, sub, flag, horizontal=False, xlabel=""):
    """One bar chart: blue bars, red for the ones the title is about."""
    fig, ax = plt.subplots(figsize=(12, 7.5), dpi=100)
    top = .84
    fig.subplots_adjust(left=.27 if horizontal else .05, right=.89 if horizontal else .95, top=top, bottom=.11)
    colors = [RED if f else BLUE for f in flag]
    labels, values = list(labels), list(values)
    span = max(max(values), 0) - min(min(values), 0)
    if horizontal:
        ax.barh(labels, values, color=colors, height=.68)
        ax.invert_yaxis()
        for i, v in enumerate(values):
            ax.text(v + span * .01, i, fmt(v), va="center", fontweight="bold")
        ax.set_xticks([])
        ax.tick_params(axis="y", length=0)
    else:
        ax.bar(labels, values, color=colors, width=.62)
        for i, v in enumerate(values):
            ax.text(i, v + span * (.015 if v >= 0 else -.015), fmt(v), ha="center",
                    va="bottom" if v >= 0 else "top", fontweight="bold")
        ax.axhline(0, color=MUTED, lw=1)
        ax.set_yticks([])
        ax.tick_params(axis="x", length=0, colors=INK)
        if max(values) <= 0:
            ax.xaxis.tick_top()
            ax.tick_params(axis="x", length=0)
            ax.xaxis.set_label_position("bottom")
        ax.set_xlabel(xlabel, labelpad=12)
    for sp in ax.spines.values():
        sp.set_visible(False)
    fig.text(.05, .94, title, fontsize=21, fontweight="bold")
    fig.text(.05, .895, sub, fontsize=14, color=MUTED)
    fig.savefig(ROOT / "images" / file, facecolor="white")
    plt.close(fig)


def main():
    (ROOT / "images").mkdir(exist_ok=True)
    t = read("stores")
    draw("01_space.png", t.store_name, t.gp_per_sqm_year, lambda v: f"{v:.0f}",
         "The five biggest stores earn the least per square metre",
         "Gross profit per sqm per year, AED. Red = stores over 8,900 sqm", t.area_sqm > 8900, True)
    t = read("breadth")
    draw("02_customers.png", t.categories, t.gp_per_year, lambda v: f"AED {v:.0f}",
         "Shoppers who buy across more categories are worth 4x more",
         "Average gross profit per customer per year", [False] * len(t),
         xlabel="Number of categories bought")
    t = read("promotions")
    draw("03_promotions.png", [f"{r:.0%} off" for r in t.discount_rate], t.incremental_gp / 1e3,
         lambda v: f"{v:.0f}k".replace("-", "−"), "Every discount level loses gross profit",
         "Incremental gross profit against a no-promotion baseline, AED, 2 years", [True] * len(t))
    t = read("stockouts")
    draw("04_inventory.png", t.iloc[:, 0], t.rate * 100, lambda v: f"{v:.1f}%",
         "Stockouts nearly double when stock runs very low",
         "Share of store-product snapshots with a stockout", [i == 0 for i in range(len(t))],
         xlabel="Stock on hand compared with reorder point")
    t = read("baskets")
    draw("05_online.png", t.order_value_aed, t.loss_making * 100, lambda v: f"{v:.0f}%",
         "Most online orders under AED 100 lose money",
         "Share of orders with a loss after delivery and picking costs", t.loss_making > .5,
         xlabel="Order value, AED")
    t = read("impact_model").sort_values("Base", ascending=False)
    draw("06_impact.png", t.Move, t.Base / 1e3, lambda v: f"AED {v:.0f}k",
         f"Seven moves add about AED {t.Base.sum()/1e3:.0f}k gross profit a year",
         "Base case, dataset scale. Two-thirds comes from the three low-effort moves",
         [False] * len(t), True)


if __name__ == "__main__":
    main()
