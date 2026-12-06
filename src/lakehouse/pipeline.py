"""Local demonstration pipeline. Databricks implementation belongs in notebooks/workspace."""
import csv
from pathlib import Path

from .quality import deduplicate_by_order_id, is_valid_order, revenue


def read_csv(path: str | Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def run_demo(data_dir: str | Path) -> dict:
    data_dir = Path(data_dir)
    raw = read_csv(data_dir / "orders.csv")
    deduped = deduplicate_by_order_id(raw)
    accepted, rejected = [], []
    for row in deduped:
        ok, reasons = is_valid_order(row)
        if ok:
            row["quantity"] = int(row["quantity"])
            row["unit_price"] = float(row["unit_price"])
            row["revenue"] = revenue(row["quantity"], row["unit_price"])
            accepted.append(row)
        else:
            rejected.append({"row": row, "reasons": reasons})
    return {"raw_count": len(raw), "deduped_count": len(deduped),
            "accepted": accepted, "rejected": rejected}
