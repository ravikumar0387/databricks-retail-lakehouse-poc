"""Local demonstration pipeline. Databricks implementation belongs in notebooks/workspace."""
import csv
import json
from pathlib import Path
from typing import Any

from .quality import DUPLICATE_ORDER_ID, is_valid_order, revenue, split_duplicates

QUARANTINE_COLUMNS = ["order_id", "reason_codes", "source_row"]


def read_csv(path: str | Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_keys(path: str | Path, key: str) -> set[str]:
    """Return the set of non-empty business keys in a reference CSV."""
    return {row[key] for row in read_csv(path) if row.get(key)}


def run_demo(data_dir: str | Path) -> dict:
    """Validate raw orders against customers and products.

    Every raw row ends up in exactly one of ``accepted``, ``rejected`` or ``duplicates``,
    so ``raw_count == len(accepted) + len(rejected) + len(duplicates)``.
    ``quarantine`` is rejected + duplicates, each as {"row": ..., "reasons": [...]}.
    """
    data_dir = Path(data_dir)
    raw = read_csv(data_dir / "orders.csv")
    customer_ids = read_keys(data_dir / "customers.csv", "customer_id")
    product_ids = read_keys(data_dir / "products.csv", "product_id")

    deduped, duplicate_rows = split_duplicates(raw)
    accepted, rejected = [], []
    for row in deduped:
        ok, reasons = is_valid_order(row, customer_ids, product_ids)
        if ok:
            row = dict(row)
            row["quantity"] = int(row["quantity"])
            row["unit_price"] = float(row["unit_price"])
            row["revenue"] = revenue(row["quantity"], row["unit_price"])
            accepted.append(row)
        else:
            rejected.append({"row": row, "reasons": reasons})
    duplicates = [{"row": row, "reasons": [DUPLICATE_ORDER_ID]} for row in duplicate_rows]
    return {"raw_count": len(raw), "deduped_count": len(deduped),
            "accepted": accepted, "rejected": rejected, "duplicates": duplicates,
            "quarantine": rejected + duplicates}


def write_quarantine(quarantine: list[dict[str, Any]], path: str | Path) -> Path:
    """Write quarantined rows to CSV: order_id, reason_codes (';'-joined), source_row (JSON)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=QUARANTINE_COLUMNS)
        writer.writeheader()
        for item in quarantine:
            row = item["row"]
            writer.writerow({
                "order_id": row.get("order_id", ""),
                "reason_codes": ";".join(item["reasons"]),
                "source_row": json.dumps(row, sort_keys=True),
            })
    return path


def main(argv: list[str] | None = None) -> None:
    """Usage: python -m lakehouse.pipeline [DATA_DIR] [QUARANTINE_CSV]"""
    import sys

    args = sys.argv[1:] if argv is None else argv
    data_dir = Path(args[0]) if args else Path("data/raw")
    out = Path(args[1]) if len(args) > 1 else Path("output/quarantine_orders.csv")
    result = run_demo(data_dir)
    write_quarantine(result["quarantine"], out)
    print(f"raw={result['raw_count']} accepted={len(result['accepted'])} "
          f"rejected={len(result['rejected'])} duplicates={len(result['duplicates'])} "
          f"quarantine_file={out}")


if __name__ == "__main__":
    main()
