# Beyond the Shopping Cart: Retail Profitability Analytics

**Where does a supermarket chain lose profit when sales are flat, and what should it fix first?**

An end-to-end analysis of a Carrefour UAE case study: 8 linked datasets, 120,000 sales lines, 20 stores and 20,000 customers over 2024 and 2025. It goes from raw data to a costed plan.

**Result:** seven moves worth an estimated **AED 688k more gross profit a year (+11.2%)** at dataset scale. Two-thirds of it comes from three low-effort changes.

![Impact by move](images/06_impact.png)

## The five profit leaks

### 1. Space: big stores, same profit

Every store earns about AED 0.3M gross profit a year, whatever its size. The five largest earn AED 28-33 per sqm, against 98 at the best store.

![Gross profit per sqm](images/01_space.png)

### 2. Customers: good shoppers are leaving

Customers who buy from 7+ categories are worth 4.3x those who buy from one or two, and 7% have churned against 54%. Meanwhile 1,257 high-value customers, worth AED 651k a year, have not bought in over 180 days.

![Customer value by breadth](images/02_customers.png)

### 3. Promotions: discounts cost more than they bring in

Each AED 1 of discount loses AED 0.75 of gross profit. Volume rises about 16% whether the discount is 5% or 40%, so deeper cuts only give away margin.

![Promotion impact](images/03_promotions.png)

### 4. Inventory: too little and too much

Products are out of stock in 8.1% of snapshots, while 28% of inventory value is excess. Stockouts show no link to days since the last refill, which suggests restocking does not follow demand.

![Stockouts](images/04_inventory.png)

### 5. Online: small baskets lose money

After delivery and picking, 29% of delivered orders lose money. Under AED 50, almost all do.

![Online orders](images/05_online.png)

## Recommendations

| Move                                       | Gross profit a year (AED) | Effort |
| ------------------------------------------ | ------------------------- | ------ |
| Cap everyday discounts at 10%              | +272k                     | Low    |
| Win back at-risk high-value shoppers       | +131k                     | Low    |
| Restock on demand, not on a calendar       | +92k                      | High   |
| Encourage shoppers into more categories    | +87k                      | Medium |
| Small-basket fee and paid express delivery | +56k                      | Low    |
| Convert store-only shoppers to omnichannel | +42k                      | Medium |
| Grow private label share by 3 points       | +7k                       | Medium |
| **Total**                                  | **+688k (+11.2%)**        |        |

With weaker assumptions the total is AED 329k (+5.4%). With stronger ones it is AED 970k (+15.8%). I would test the three low-effort moves in four stores for 90 days, against four matched control stores, before any roll-out.

## Method

1. **Clean:** fixed the data issues listed in the [cleaning log](docs/data_cleaning_log.md), including unreliable promotion IDs and cancelled orders still counted as sales.
2. **Analyse:** store productivity, customer segmentation, promotion incrementality, stock position and online order economics.
3. **Size:** a seven-lever impact model with conservative, base and upside scenarios. See the [assumptions](docs/assumptions.md).

**Tools:** Python (pandas, NumPy, Matplotlib), Excel

## Run it

The raw data is not included ([details](data/README.md)). With the CSVs in `data/`:

```bash
pip install -r requirements.txt
python src/analysis.py       # headline figures and summary tables
python src/impact_model.py   # value of each move, three scenarios
python src/charts.py         # the charts above
```

```
├── data/       what the raw files contain (files not included)
├── docs/       cleaning log and assumptions
├── images/     charts
├── results/    summary tables
└── src/        data_prep.py, analysis.py, impact_model.py, charts.py
```

## Limitations

- The dataset is a case-study sample and shows signs of being simulated, such as an identical 16% promotion lift at every discount level. The findings describe this dataset, not Carrefour's actual business.
- The promotion analysis leaves out extra store traffic, which is why the plan starts with a controlled test.
- There is no data on rent, staff or IT cost, so results are gross profit, not net profit.
