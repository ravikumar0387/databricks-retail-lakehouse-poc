# Retail Lakehouse POC | Python + Databricks SQL (Delta Lake)

**Self-directed portfolio POC** using synthetic retail data only. Not production or client work.
This README separates what is **built and runnable today** from what is **planned**.

## Status at a glance

| Area | Status |
|------|--------|
| Local Python pipeline: order validation, dedupe, revenue (`src/lakehouse/`) | Built |
| Unit tests (`tests/`, pytest) | Built (4 tests) |
| Lint + test CI (`.github/workflows/ci.yml`, ruff + pytest) | Built |
| Data-quality baseline of the sample CSVs (`docs/data-quality-baseline.md`) | Built |
| Illustrative Databricks SQL for orders: Bronze, Silver, Gold fact (`sql/`) | Built, **not yet run on Databricks** |
| Referential checks (orphan customer/product keys) | Planned |
| Quarantine table with reason codes (Spark/Delta) | Planned (Python returns rejects in memory only) |
| Gold dimensions (`dim_customer`, `dim_product`, date dim) and SCD Type 2 | Planned |
| Databricks notebooks / PySpark Bronze-Silver-Gold jobs | Planned |
| `.claude/` project skill and reviewer agents | Planned |
| Runbook, screenshots (`docs/images/`) | Planned |

## Architecture
Solid boxes exist today; dashed boxes are planned.

```mermaid
flowchart LR
  A[CSV demo data] --> B[Bronze: raw Delta table - SQL only]
  B --> C[Silver: typed, deduplicated, validated]
  C -.-> D[Quarantine: rejected records - planned]
  C --> E[Gold: fact_sales]
  E -.-> E2[Gold dimensions + SCD2 - planned]
  E -.-> F[SQL analytics / BI - planned]
  G[GitHub] --> H[GitHub Actions: ruff + pytest]
```

### Layers
- **Bronze (SQL, built):** `bronze_orders` from CSV via `read_files`, with an `ingested_at` timestamp.
- **Silver (built, Python + SQL):** typed casts, de-duplication, date / quantity / price checks.
  Referential checks against customers and products are **planned**.
- **Quarantine (planned):** the Python pipeline already returns rejected rows with reason codes;
  persisting them to a Delta table is not built yet. The SQL version filters invalid rows out.
- **Gold (partly built):** `gold_fact_sales` exists in SQL. Dimensions and SCD2 are planned.

## Repository map
- `data/raw/`: small synthetic CSVs with intentional quality defects.
- `src/lakehouse/`: local, pure-Python validation and pipeline logic (no Spark needed).
- `sql/`: illustrative Databricks SQL for the orders medallion flow.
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
python -c "from lakehouse.pipeline import run_demo; r = run_demo('data/raw'); print(r['raw_count'], r['deduped_count'], len(r['accepted']), len(r['rejected']))"
# 11 10 8 2
```

## Known gaps
- Orphan customer `C999` (order `O1008`) is **accepted** today: there is no referential check in
  Python or SQL yet.
- Returned order `O1005` is counted in revenue; status handling is not modelled yet.
- De-duplication keeps the first occurrence; a real source would order by a source timestamp.

See `docs/data-quality-baseline.md` for the full profile.

## Databricks execution (planned, not yet demonstrated)
The SQL in `sql/` is written for Databricks but has not been run for this POC. To try it:
1. Create a Databricks Free Edition workspace (availability and limits may vary).
2. Connect this repository through a Databricks Git folder.
3. Create a catalog/schema (e.g. `portfolio_retail.lakehouse`) and a volume, and upload `data/raw`.
4. Adapt catalog, schema and volume paths in `sql/01_bronze_silver_gold.sql`, then run it.
5. Capture screenshots of tables and successful runs into `docs/images/` before claiming a cloud run.

## Public portfolio checklist
- Keep this repository public and pinned on your GitHub profile.
- Add screenshots (no secrets or personal data) to `docs/images/` once cloud runs exist.
- Optionally publish `docs/PORTFOLIO_SITE.md` via GitHub Pages.
- Describe it as a **self-directed POC with synthetic data**, not production client delivery.

## Security
Never commit tokens, `.env` files, cloud credentials, private data or sensitive workspace URLs.
Use GitHub Secrets and Databricks secret scopes for real credentials.
