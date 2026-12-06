import csv
import json
from pathlib import Path

from lakehouse.pipeline import run_demo, write_quarantine

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"


def test_reconciliation_on_sample_data():
    result = run_demo(DATA_DIR)
    accepted, rejected, duplicates = result["accepted"], result["rejected"], result["duplicates"]
    assert result["raw_count"] == 11
    assert (len(accepted), len(rejected), len(duplicates)) == (7, 3, 1)
    assert result["raw_count"] == len(accepted) + len(rejected) + len(duplicates)


def test_reason_codes_on_sample_data():
    result = run_demo(DATA_DIR)
    reasons = {item["row"]["order_id"]: item["reasons"] for item in result["rejected"]}
    assert reasons == {
        "O1008": ["unknown_customer_id"],
        "O1009": ["invalid_order_date"],
        "O1010": ["quantity_must_be_positive"],
    }
    assert [(d["row"]["order_id"], d["reasons"]) for d in result["duplicates"]] == [
        ("O1007", ["duplicate_order_id"])
    ]
    assert "O1008" not in {row["order_id"] for row in result["accepted"]}


def test_write_quarantine(tmp_path):
    result = run_demo(DATA_DIR)
    out = write_quarantine(result["quarantine"], tmp_path / "quarantine" / "orders.csv")
    with open(out, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert [(r["order_id"], r["reason_codes"]) for r in rows] == [
        ("O1008", "unknown_customer_id"),
        ("O1009", "invalid_order_date"),
        ("O1010", "quantity_must_be_positive"),
        ("O1007", "duplicate_order_id"),
    ]
    assert json.loads(rows[0]["source_row"])["customer_id"] == "C999"
