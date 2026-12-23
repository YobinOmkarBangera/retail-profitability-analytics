# Assumptions

**Definitions**
- Reference date: 1 January 2026. Annual figures are two-year totals divided by two.
- Churned: no purchase in more than 180 days.
- At-risk high-value: churned, with gross profit at or above the 60th percentile.
- Excess stock: anything above 3x the reorder point.
- Online contribution: gross profit less delivery and picking cost. The data has no delivery-fee income.

**Promotion baseline**
- Without a promotion, the same line would have sold quantity ÷ 1.16 at list price.
- This leaves out any extra store traffic a promotion might bring.

**Impact model (base case)**

| Move | How it is sized | Judgement inputs |
|---|---|---|
| Cap discounts at 10% | Discount given above 10%, per year | Keep 50% of the saving |
| Win back at-risk shoppers | Their annual gross profit, less offer cost | 25% recovered, AED 25 per customer |
| Demand-driven replenishment | Sales recovered as stockouts fall from 8.1% to 5.5% | 50% of shoppers walk away at a stockout |
| Grow basket breadth | Profit gap between 3-4 and 5-6 category shoppers | 10% move up |
| Online basket and express fees | AED 15 under AED 100, AED 10 for express | 70% of orders stay or accept |
| Convert to omnichannel | Profit gap against store-only shoppers | 15% convert, half the gap is causal |
| Grow private label share | Margin gap against other brands (1.1 points) | 3% of sales shift |

The conservative and upside inputs are in [`src/impact_model.py`](../src/impact_model.py). Some moves may overlap slightly, so treat the total as an estimate.
