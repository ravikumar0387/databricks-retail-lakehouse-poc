from collections.abc import Collection
from datetime import date
from typing import Any

DUPLICATE_ORDER_ID = "duplicate_order_id"


def is_valid_order(
    row: dict[str, Any],
    known_customer_ids: Collection[str] | None = None,
    known_product_ids: Collection[str] | None = None,
) -> tuple[bool, list[str]]:
    """Return validity and explicit rejection reasons for a normalized order.

    When reference key sets are given, a present but unknown customer_id or product_id is
    rejected (``unknown_customer_id`` / ``unknown_product_id``). When they are omitted, the
    referential checks are skipped.
    """
    reasons = []
    if not row.get("order_id"):
        reasons.append("missing_order_id")
    customer_id = row.get("customer_id")
    if not customer_id:
        reasons.append("missing_customer_id")
    elif known_customer_ids is not None and customer_id not in known_customer_ids:
        reasons.append("unknown_customer_id")
    product_id = row.get("product_id")
    if not product_id:
        reasons.append("missing_product_id")
    elif known_product_ids is not None and product_id not in known_product_ids:
        reasons.append("unknown_product_id")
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


def split_duplicates(
    rows: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Split rows into (first occurrence per order_id, later duplicates), preserving order.

    Keeps the first occurrence deterministically; production would order by source timestamp.
    """
    seen = set()
    kept, duplicates = [], []
    for row in rows:
        key = row.get("order_id")
        if key in seen:
            duplicates.append(row)
        else:
            seen.add(key)
            kept.append(row)
    return kept, duplicates


def deduplicate_by_order_id(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Keep first occurrence deterministically; production would use source timestamp ordering."""
    return split_duplicates(rows)[0]


def revenue(quantity: int, unit_price: float) -> float:
    return round(int(quantity) * float(unit_price), 2)
