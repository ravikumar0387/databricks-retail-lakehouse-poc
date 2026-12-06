from lakehouse.quality import deduplicate_by_order_id, is_valid_order, revenue, split_duplicates


def valid():
    return {"order_id":"O1","customer_id":"C1","product_id":"P1",
            "order_date":"2025-01-01","quantity":"2","unit_price":"3.50"}

def test_valid_order():
    assert is_valid_order(valid()) == (True, [])

def test_invalid_date_and_quantity():
    row = valid()
    row["order_date"] = "not-a-date"
    row["quantity"] = "-2"
    ok, reasons = is_valid_order(row)
    assert not ok
    assert "invalid_order_date" in reasons
    assert "quantity_must_be_positive" in reasons

def test_deduplication():
    rows = [{"order_id":"O1","v":1},{"order_id":"O1","v":2},{"order_id":"O2"}]
    assert deduplicate_by_order_id(rows) == [rows[0], rows[2]]

def test_revenue():
    assert revenue(3, 4.25) == 12.75

def test_unknown_customer_and_product():
    row = valid()
    row["customer_id"] = "C999"
    row["product_id"] = "P999"
    ok, reasons = is_valid_order(row, {"C1"}, {"P1"})
    assert not ok
    assert reasons == ["unknown_customer_id", "unknown_product_id"]


def test_known_keys_pass_and_checks_skipped_without_reference():
    assert is_valid_order(valid(), {"C1"}, {"P1"}) == (True, [])
    row = valid()
    row["customer_id"] = "C999"
    assert is_valid_order(row) == (True, [])


def test_split_duplicates():
    rows = [{"order_id": "O1", "v": 1}, {"order_id": "O1", "v": 2}, {"order_id": "O2"}]
    assert split_duplicates(rows) == ([rows[0], rows[2]], [rows[1]])
