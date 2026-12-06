-- Adapt catalog/schema and paths to your Databricks workspace.
-- Illustrative Databricks SQL; not yet run on Databricks.
CREATE SCHEMA IF NOT EXISTS portfolio_retail.lakehouse;
USE CATALOG portfolio_retail;
USE SCHEMA lakehouse;

-- -----------------------------------------------------------------------------
-- Bronze: raw orders, plus customers and products as the reference data the
-- Silver order checks need. Customer/product definitions match
-- 02_dimensions.sql, which re-creates them before building the dimensions.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS bronze_orders
USING DELTA AS
SELECT *, current_timestamp() AS ingested_at
FROM read_files('/Volumes/portfolio_retail/lakehouse/demo/orders.csv',
                format => 'csv', header => true);

CREATE OR REPLACE TABLE bronze_customers
USING DELTA AS
SELECT *, _metadata.file_path AS source_file, current_timestamp() AS ingested_at
FROM read_files('/Volumes/portfolio_retail/lakehouse/demo/customers.csv',
                format => 'csv', header => true, inferSchema => false);

CREATE OR REPLACE TABLE bronze_products
USING DELTA AS
SELECT *, _metadata.file_path AS source_file, current_timestamp() AS ingested_at
FROM read_files('/Volumes/portfolio_retail/lakehouse/demo/products.csv',
                format => 'csv', header => true, inferSchema => false);

-- -----------------------------------------------------------------------------
-- Silver staging: every Bronze order with its reason codes. Same rules and
-- codes as src/lakehouse/quality.py. The first copy of an order_id is checked;
-- later copies get duplicate_order_id. Every Bronze row lands in exactly one of
-- silver_orders or silver_orders_quarantine (no silent drops).
-- -----------------------------------------------------------------------------
CREATE OR REPLACE TEMPORARY VIEW orders_checked AS
WITH ranked AS (
  SELECT o.*,
         row_number() OVER (PARTITION BY o.order_id ORDER BY o.ingested_at) AS rn
  FROM bronze_orders o
),
customers AS (
  SELECT DISTINCT trim(customer_id) AS customer_id FROM bronze_customers
  WHERE nullif(trim(customer_id), '') IS NOT NULL
),
products AS (
  SELECT DISTINCT trim(product_id) AS product_id FROM bronze_products
  WHERE nullif(trim(product_id), '') IS NOT NULL
)
SELECT r.*,
  CASE WHEN r.rn > 1 THEN array('duplicate_order_id')
  ELSE filter(array(
    CASE WHEN nullif(trim(r.order_id), '') IS NULL THEN 'missing_order_id' END,
    CASE WHEN nullif(trim(r.customer_id), '') IS NULL THEN 'missing_customer_id'
         WHEN c.customer_id IS NULL THEN 'unknown_customer_id' END,
    CASE WHEN nullif(trim(r.product_id), '') IS NULL THEN 'missing_product_id'
         WHEN p.product_id IS NULL THEN 'unknown_product_id' END,
    CASE WHEN try_cast(r.order_date AS DATE) IS NULL THEN 'invalid_order_date' END,
    CASE WHEN try_cast(r.quantity AS INT) IS NULL THEN 'quantity_not_integer'
         WHEN try_cast(r.quantity AS INT) <= 0 THEN 'quantity_must_be_positive' END,
    CASE WHEN try_cast(r.unit_price AS DECIMAL(10,2)) IS NULL THEN 'unit_price_not_numeric'
         WHEN try_cast(r.unit_price AS DECIMAL(10,2)) < 0
           THEN 'unit_price_must_not_be_negative' END
  ), x -> x IS NOT NULL)
  END AS reason_codes
FROM ranked r
LEFT JOIN customers c ON c.customer_id = trim(r.customer_id)
LEFT JOIN products  p ON p.product_id  = trim(r.product_id);

-- Quarantine: rejected and duplicate orders, raw values kept as strings.
CREATE OR REPLACE TABLE silver_orders_quarantine
USING DELTA
COMMENT 'Orders rejected by Silver checks, with reason codes' AS
SELECT order_id, customer_id, product_id, order_date, quantity, unit_price, status,
       reason_codes, ingested_at, current_timestamp() AS quarantined_at
FROM orders_checked
WHERE size(reason_codes) > 0;

-- Silver: clean, typed, one row per order_id.
CREATE OR REPLACE TABLE silver_orders
USING DELTA AS
SELECT
  trim(order_id) AS order_id, trim(customer_id) AS customer_id,
  trim(product_id) AS product_id,
  try_cast(order_date AS DATE) AS order_date,
  try_cast(quantity AS INT) AS quantity,
  try_cast(unit_price AS DECIMAL(10,2)) AS unit_price,
  status
FROM orders_checked
WHERE size(reason_codes) = 0;

CREATE OR REPLACE TABLE gold_fact_sales
USING DELTA AS
SELECT order_id, customer_id, product_id, order_date,
       quantity, unit_price, quantity * unit_price AS sales_amount, status
FROM silver_orders;

-- -----------------------------------------------------------------------------
-- Checks (sample data expectations).
-- -----------------------------------------------------------------------------
-- Reconciliation: bronze = silver + rejected + duplicates.
-- Expect bronze_rows 11, accepted 7, rejected 3, duplicates 1, balanced = true.
SELECT b.n AS bronze_rows, s.n AS accepted, q.rejected, q.duplicates,
       b.n = s.n + q.rejected + q.duplicates AS balanced
FROM (SELECT count(*) AS n FROM bronze_orders) b
CROSS JOIN (SELECT count(*) AS n FROM silver_orders) s
CROSS JOIN (
  SELECT count_if(NOT array_contains(reason_codes, 'duplicate_order_id')) AS rejected,
         count_if(array_contains(reason_codes, 'duplicate_order_id'))     AS duplicates
  FROM silver_orders_quarantine) q;

-- Expect O1007 duplicate_order_id, O1008 unknown_customer_id,
-- O1009 invalid_order_date, O1010 quantity_must_be_positive.
SELECT order_id, reason_codes FROM silver_orders_quarantine ORDER BY order_id;
