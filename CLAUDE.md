# CLAUDE.md

Guidance for Claude (and humans) working in this repository.

## What this is
A self-directed retail lakehouse **portfolio POC** on synthetic data. The README's status table
is the source of truth for what is built vs planned. Keep it accurate when you change anything.

## Hard rules
- Synthetic data only. Never add real customer, client or personal data.
- Never commit secrets: tokens, `.env`, cloud credentials, workspace URLs with identifiers.
- Never claim a Databricks/cloud run, production use or client delivery unless the user provides
  evidence (screenshots or run logs in `docs/images/`).
- Do not modify `data/raw/*.csv`; the defects in them are intentional test cases.
- Ask before adding dependencies or anything that needs credentials.

## Conventions
- Python 3.10+, type hints, small pure functions, no Spark dependency in `src/lakehouse/`.
- Lint with ruff (config in `pyproject.toml`, line length 100).
- Tests with pytest; tests must be deterministic and run offline.
- Rejected records always carry explicit reason codes; no silent drops.
- New features start as "Planned" in the README and move to "Built" only when code and tests exist.

## Commands
```bash
pip install -r requirements-dev.txt && pip install -e .
ruff check .          # lint (CI runs this)
pytest -q             # tests (CI runs this)
```

## Data contract (sample data)
- `customers`: `customer_id` (business key), customer_name, email, city, state, created_date
- `products`: `product_id` (business key), product_name, category, unit_price
- `orders`: `order_id` (business key), customer_id → customers, product_id → products,
  order_date (ISO date), quantity (int > 0), unit_price (>= 0), status
- Baseline profile and planted defects: `docs/data-quality-baseline.md`
