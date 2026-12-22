# Data contract and metric governance
Synthetic retail portfolio only; amounts in INR, no GST or tax model. 2024–2026 are simulated periods, including future dates relative to project creation. All IDs are fictional. No personal data.

| Table | Grain | Description |
|---|---|---|
| dim_date | day | calendar year, quarter, month and month start |
| dim_branch | branch | eight branches across four regions |
| dim_product | product | 120 products, four categories, list price and unit cost |
| dim_customer | customer | 8,000 fictional IDs and segments |
| fact_sales | sale/order | one order per transaction, gross, discount, refunds, net, COGS |
| fact_finance | month × branch | independent synthetic revenue/profit budgets and operating expenses |
| fact_inventory | month × branch × product | opening, receipts, net sales, closing quantities and values |

Net revenue = gross sales − discounts − refunds; gross profit = net revenue − cost of sold units net of returns; operating profit = gross profit − branch-level opex. Returns are simulated as refunded units within the same transaction; no return timing or tax model. Repeat customers are those with >1 order within selected scope. Stock turnover is period COGS divided by mean opening and ending stock value; not annualized. Month-level stock is a snapshot, never summed over time. Low stock is ending units <= reorder point; it is not a learned stockout prediction. Budgets are independent assumptions. The three-month moving average is a scenario baseline, not a validated forecast. No claims of real commercial impact.
