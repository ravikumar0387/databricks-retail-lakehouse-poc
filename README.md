# Retail Lakehouse POC | Python + Databricks SQL (Delta Lake)

**Self-directed portfolio POC** using synthetic retail data only. Not production or client work.
This README separates what is **built and runnable today** from what is **planned**.

## Status at a glance

| Area | Status |
|------|--------|
| Local Python pipeline: order validation, dedupe, revenue (`src/lakehouse/`) | Built |
| Unit tests (`tests/`, pytest) | Built (10 tests, incl. raw = accepted + rejected + duplicates) |
| Lint + test CI (`.github/workflows/ci.yml`, ruff + pytest) | Built |
| Data-quality baseline of the sample CSVs (`docs/data-quality-baseline.md`) | Built |
| Illustrative Databricks SQL for orders: Bronze, Silver, Gold fact (`sql/`) | Built, **not yet run on Databricks** |
| Referential checks (orphan customer/product keys), Python + SQL | Built (SQL **not yet run on Databricks**) |
| Order quarantine with reason codes: CSV file (Python), `silver_orders_quarantine` Delta table (SQL) | Built (SQL **not yet run on Databricks**) |
| Gold dimensions (`sql/02_dimensions.sql`): `dim_customer` SCD Type 2, `dim_product` SCD Type 1, `dim_date` | Built, **not yet run on Databricks** |
| Databricks notebooks / PySpark Bronze-Silver-Gold jobs | Planned |
| `.claude/` project skill and reviewer agents | Planned |
| Runbook, screenshots (`docs/images/`) | Planned |

## Architecture
Solid boxes exist today; dashed boxes are planned.

```mermaid
flowchart LR
  A[CSV demo data] --> B[Bronze: raw Delta table - SQL only]
  B --> C[Silver: typed, deduplicated, validated]
  C --> D[Quarantine: rejected + duplicate orders]
  C --> E[Gold: fact_sales]
  C --> E2[Gold dimensions: customer SCD2, product, date]
  E -.-> F[SQL analytics / BI - planned]
  G[GitHub] --> H[GitHub Actions: ruff + pytest]
```

### Layers
- **Bronze (SQL, built):** `bronze_orders` from CSV via `read_files`, with an `ingested_at` timestamp.
- **Silver (built, Python + SQL):** typed casts, de-duplication, date / quantity / price checks,
  and referential checks that each order's customer and product exist.
- **Quarantine (built, Python + SQL):** every rejected or duplicate order is kept with reason codes,
  in a CSV file (Python) or the `silver_orders_quarantine` Delta table (SQL). Every raw row lands in
  exactly one of accepted, rejected or duplicate.
- **Gold (built in SQL):** `gold_fact_sales`, plus `gold_dim_customer` (SCD Type 2),
  `gold_dim_product` (SCD Type 1) and `gold_dim_date` in `sql/02_dimensions.sql`. The fact does
  not carry surrogate keys yet.

## Repository map
- `data/raw/`: small synthetic CSVs with intentional quality defects.
- `src/lakehouse/`: local, pure-Python validation and pipeline logic (no Spark needed).
- `sql/`: illustrative Databricks SQL: orders medallion flow (01) and Gold dimensions (02).
- `tests/`: pytest unit tests for the quality functions.
- `.github/workflows/ci.yml`: runs ruff and pytest on push and pull request.
- `docs/`: architecture decisions, data dictionary, data-quality baseline, portfolio copy,
  Claude prompt playbook.
- `CLAUDE.md`: conventions for AI-assisted work in this repo.

## Quick start (local)
Python 3.10+:
```bash
python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
pip install -e .
ruff check .
pytest -q
```

Run the local demo pipeline on the sample data:
```bash
python -m lakehouse.pipeline data/raw output/quarantine_orders.csv
# raw=11 accepted=7 rejected=3 duplicates=1 quarantine_file=output/quarantine_orders.csv
```

## Known gaps
- Returned order `O1005` is counted in revenue; status handling is not modelled yet.
- De-duplication keeps the first occurrence; a real source would order by a source timestamp.

See `docs/data-quality-baseline.md` for the full profile.

## Databricks execution (planned, not yet demonstrated)
The SQL in `sql/` is written for Databricks but has not been run for this POC. To try it:
1. Create a Databricks Free Edition workspace (availability and limits may vary).
2. Connect this repository through a Databricks Git folder.
3. Create a catalog/schema (e.g. `portfolio_retail.lakehouse`) and a volume, and upload `data/raw`.
4. Adapt catalog, schema and volume paths in `sql/01_bronze_silver_gold.sql` and
   `sql/02_dimensions.sql`, then run them in that order.
5. Capture screenshots of tables and successful runs into `docs/images/` before claiming a cloud run.

## Public portfolio checklist
- Keep this repository public and pinned on your GitHub profile.
- Add screenshots (no secrets or personal data) to `docs/images/` once cloud runs exist.
- Optionally publish `docs/PORTFOLIO_SITE.md` via GitHub Pages.
- Describe it as a **self-directed POC with synthetic data**, not production client delivery.

## Security
Never commit tokens, `.env` files, cloud credentials, private data or sensitive workspace URLs.
Use GitHub Secrets and Databricks secret scopes for real credentials.
