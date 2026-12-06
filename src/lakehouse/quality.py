from datetime import date
from typing import Any


def is_valid_order(row: dict[str, Any]) -> tuple[bool, list[str]]:
    """Return validity and explicit rejection reasons for a normalized order."""
    reasons = []
    if not row.get("order_id"):
        reasons.append("missing_order_id")
    if not row.get("customer_id"):
        reasons.append("missing_customer_id")
    if not row.get("product_id"):
        reasons.append("missing_product_id")
    try:
        date.fromisoformat(str(row.get("order_date", "")))
    except ValueError:
        reasons.append("invalid_order_date")
    try:
        if int(row.get("quantity", 0)) <= 0:
            reasons.append("quantity_must_be_positive")
    except (TypeError, ValueError):
        reasons.append("quantity_not_integer")
    try:
        if float(row.get("unit_price", 0)) < 0:
            reasons.append("unit_price_must_not_be_negative")
    except (TypeError, ValueError):
        reasons.append("unit_price_not_numeric")
    return not reasons, reasons

def deduplicate_by_order_id(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Keep first occurrence deterministically; production would use source timestamp ordering."""
    seen = set()
    output = []
    for row in rows:
        key = row.get("order_id")
        if key not in seen:
            seen.add(key)
            output.append(row)
    return output

def revenue(quantity: int, unit_price: float) -> float:
    return round(int(quantity) * float(unit_price), 2)
