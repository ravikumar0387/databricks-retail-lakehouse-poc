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
| O1007 | Exact duplicate row | order_id unique | Yes: second copy dropped by dedupe |
| O1008 | Customer `C999` not in customers.csv | customer_id → customers | **No: accepted (gap)** |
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
| Accepted | 8 (includes orphan O1008) |
| Rejected | 2 (O1009, O1010) |

Check: 11 raw = 8 accepted + 2 rejected + 1 duplicate.

**Expected once referential checks are built:** 7 accepted, 3 rejected (adding O1008 with an
orphan-customer reason code).

## Databricks SQL (`sql/01_bronze_silver_gold.sql`)
Same date, quantity and price filters plus `SELECT DISTINCT`, so it would also accept O1008.
Rejected rows are filtered out rather than quarantined. Not yet run on Databricks.
