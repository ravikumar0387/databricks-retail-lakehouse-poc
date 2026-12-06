# Data dictionary (demo)

## Source / Bronze
- customers: customer_id (business key), customer_name, email (synthetic), city, state, created_date
- products: product_id (business key), product_name, category, unit_price
- orders: order_id (business key), customer_id, product_id, order_date, quantity, unit_price, status
- Bronze adds `source_file` and `ingested_at` to customers and products; orders add `ingested_at`.
- fact_sales grain: one accepted order line per order_id in this simplified sample
- intentionally invalid examples: duplicate order, unknown customer, invalid date, negative quantity

## Silver
### silver_orders — one accepted row per order_id
Orders that pass every check below. Feeds `gold_fact_sales`.

### silver_orders_quarantine — rejected and duplicate orders
Raw order columns (strings) plus `reason_codes` (ARRAY<STRING>), `ingested_at`, `quarantined_at`.
The Python pipeline writes the same rows to a CSV (`order_id`, `reason_codes` joined by `;`,
`source_row` as JSON). Reason codes:
| Code | Rule |
|---|---|
| missing_order_id / missing_customer_id / missing_product_id | Key is empty |
| unknown_customer_id | customer_id not in customers |
| unknown_product_id | product_id not in products |
| invalid_order_date | order_date is not an ISO date |
| quantity_not_integer / quantity_must_be_positive | quantity is an integer > 0 |
| unit_price_not_numeric / unit_price_must_not_be_negative | unit_price is a number >= 0 |
| duplicate_order_id | Later copy of an order_id already seen (first copy is checked) |

Reconciliation: raw orders = accepted + rejected + duplicates.

### silver_customers — one row per customer_id
| Column | Type | Notes |
|---|---|---|
| customer_id | STRING | Business key, trimmed and upper-cased |
| customer_name | STRING | Trimmed |
| email | STRING | Synthetic, trimmed and lower-cased |
| city | STRING | Initcap |
| state | STRING | Upper-cased |
| created_date | DATE | Rows with an unparseable date are excluded |
| row_hash | STRING | SHA-256 over name, email, city, state; drives SCD2 change detection |

### silver_products — one row per product_id
| Column | Type | Notes |
|---|---|---|
| product_id | STRING | Business key |
| product_name | STRING | |
| category | STRING | Initcap |
| list_price | DECIMAL(10,2) | From source unit_price; negative prices excluded |

## Gold
### gold_dim_customer — SCD Type 2
Grain: one row per customer version. Tracked attributes: customer_name, email, city, state.
| Column | Type | Notes |
|---|---|---|
| customer_sk | BIGINT | Surrogate key (identity). -1 = Unknown member |
| customer_id | STRING | Business key; not unique across versions |
| customer_name, email, city, state | STRING | Attribute values for this version |
| created_date | DATE | From source |
| row_hash | STRING | Hash of tracked attributes for this version |
| valid_from | DATE | Inclusive. First version = created_date; later versions = load date |
| valid_to | DATE | Exclusive. 9999-12-31 for the current version |
| is_current | BOOLEAN | Exactly one true row per customer_id |
| updated_at | TIMESTAMP | Last time the row was written |

Lookup rule for facts: `order_date >= valid_from AND order_date < valid_to`; no match → customer_sk -1.

### gold_dim_product — SCD Type 1
Grain: one row per product_id; changes overwrite in place.
| Column | Type | Notes |
|---|---|---|
| product_sk | BIGINT | Surrogate key (identity). -1 = Unknown member |
| product_id | STRING | Business key, unique |
| product_name | STRING | |
| category | STRING | |
| list_price | DECIMAL(10,2) | Catalogue price; the price paid stays on the fact |
| updated_at | TIMESTAMP | Last change |

### gold_dim_date — calendar
Grain: one row per day, 2025-01-01 to 2026-12-31 (widen for real use).
| Column | Type | Notes |
|---|---|---|
| date_key | INT | Smart key yyyymmdd, e.g. 20250501 |
| full_date | DATE | |
| year, quarter, month | INT | |
| month_name | STRING | e.g. May |
| year_month | STRING | e.g. 2025-05 |
| day_of_month | INT | |
| day_of_week | INT | 1 = Monday ... 7 = Sunday |
| day_name | STRING | e.g. Thursday |
| iso_week | INT | ISO week number |
| is_weekend | BOOLEAN | Saturday or Sunday |
| is_month_end | BOOLEAN | |

## Known limitations
- A customer removed from the source is not closed out in dim_customer (no soft-delete handling yet).
- Two changes to one customer on the same load date leave a zero-length version.
- Rejected customer/product rows are filtered, not yet written to a quarantine table.
