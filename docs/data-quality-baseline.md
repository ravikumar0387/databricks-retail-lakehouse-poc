# Data-quality baseline

Observed profile of `data/raw/*.csv` as of 2026-12-06. The defects are **intentional** test
cases; do not fix them in the raw files.

## Row counts and nulls

| File | Rows | Business key | Empty values |
|------|------|--------------|--------------|
| customers.csv | 4 | customer_id (unique) | none |
| products.csv | 4 | product_id (unique) | none |
| orders.csv | 11 | order_id (10 distinct) | none |

## Defects in orders.csv

| Order | Defect | Rule | Handled by local pipeline today? |
|-------|--------|------|----------------------------------|
| O1007 | Exact duplicate row | order_id unique | Yes: second copy quarantined `duplicate_order_id` |
| O1008 | Customer `C999` not in customers.csv | customer_id → customers | Yes: rejected `unknown_customer_id` |
| O1009 | `order_date` = `bad-date` | ISO date | Yes: rejected `invalid_order_date` |
| O1010 | `quantity` = -1 | quantity > 0 | Yes: rejected `quantity_must_be_positive` |

Other observations:
- All product_ids in orders exist in products.csv, and every order's unit_price matches the
  product list price.
- Status values: `Completed` (10), `Returned` (1, O1005). Returned orders are currently counted in
  revenue; status handling is not modelled yet.

## Reconciliation (local pipeline, `run_demo('data/raw')`)

| Stage | Count |
|-------|-------|
| Raw rows | 11 |
| After dedupe | 10 (1 duplicate removed) |
| Accepted | 7 |
| Rejected | 3 (O1008, O1009, O1010) |

Check: 11 raw = 7 accepted + 3 rejected + 1 duplicate (asserted in `tests/test_pipeline.py`).

## Databricks SQL (`sql/01_bronze_silver_gold.sql`)
Same rules and reason codes as the Python pipeline, including the customer/product checks.
Rejected and duplicate rows go to `silver_orders_quarantine`; a reconciliation query at the end of
the file expects 11 = 7 + 3 + 1. The Silver/quarantine logic was checked against the sample CSVs in
local open-source Spark only; not yet run on Databricks.
