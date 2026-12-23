# Data cleaning log

| Issue found | What I did |
|---|---|
| Two date formats (DD-MM-YYYY, and YYYY-MM-DD in promotions) | Parsed each explicitly |
| `promotion_id` on sales lines is unreliable: only 0.1% fall inside that campaign's dates and category | Ignored it. Matched discounted lines to campaigns by date and category instead |
| 832 cancelled online orders still carry sales and profit | Removed them from sales |
| `unit_selling_price` is already net of discount | Rebuilt list price and discount value |
| Quantities are fractional (1.16, 1.10...) because uplift factors are built into the data | Kept them. The 1.16 factor is the promotion volume lift |
| Returns are refunded at 70% of line value | Kept them as negative sales. Left out of the promotion analysis |
| 102 conflicting duplicate inventory snapshots | Kept the latest snapshot |
| `stockout_flag` is 1 on some rows that still show stock | Read as "a stockout happened during the cycle" |
| 33% of customers bought before their sign-up date | Treated sign-up as the loyalty enrolment date |
| No key links products to suppliers | Kept supplier findings out of the impact model |
| Online ratings do not move with delay, substitution or cancellation | Reported as a measurement gap, not used as a driver |
