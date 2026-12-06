-- Adapt catalog/schema and paths to your Databricks workspace.
CREATE SCHEMA IF NOT EXISTS portfolio_retail.lakehouse;

CREATE TABLE IF NOT EXISTS portfolio_retail.lakehouse.bronze_orders
USING DELTA AS
SELECT *, current_timestamp() AS ingested_at
FROM read_files('/Volumes/portfolio_retail/lakehouse/demo/orders.csv',
                format => 'csv', header => true);

-- Illustrative Silver SQL: validate/standardize; invalid rows should be written
-- to a separate quarantine table in a production implementation.
CREATE OR REPLACE TABLE portfolio_retail.lakehouse.silver_orders
USING DELTA AS
SELECT DISTINCT
  order_id, customer_id, product_id,
  try_cast(order_date AS DATE) AS order_date,
  try_cast(quantity AS INT) AS quantity,
  try_cast(unit_price AS DECIMAL(10,2)) AS unit_price,
  status
FROM portfolio_retail.lakehouse.bronze_orders
WHERE try_cast(order_date AS DATE) IS NOT NULL
  AND try_cast(quantity AS INT) > 0
  AND try_cast(unit_price AS DECIMAL(10,2)) >= 0;

CREATE OR REPLACE TABLE portfolio_retail.lakehouse.gold_fact_sales
USING DELTA AS
SELECT order_id, customer_id, product_id, order_date,
       quantity, unit_price, quantity * unit_price AS sales_amount, status
FROM portfolio_retail.lakehouse.silver_orders;
