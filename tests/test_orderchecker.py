"""Common test suite: the SAME 10 cases run against the code-based implementation.

Run:  PYTHONPATH=orderchecker_root python3 -m pytest -q tests
  - final version:    PYTHONPATH=. (default)
  - baseline version: PYTHONPATH=baseline_v1
"""
import pytest

from orderchecker import check_order

# (id, item, requested, stock, expected_output)
CASES = [
    ("TC01 normal approve", "Pen", "3", "10",
     "APPROVED: Pen x3 fulfilled, 0 unfulfilled."),
    ("TC02 boundary: requested == stock", "Pen", "10", "10",
     "APPROVED: Pen x10 fulfilled, 0 unfulfilled."),
    ("TC03 partial fulfilment", "Pen", "12", "10",
     "PARTIAL: Pen x10 fulfilled, 2 unfulfilled."),
    ("TC04 out of stock", "Pen", "1", "0",
     "REJECTED: Pen is out of stock, 1 unfulfilled."),
    ("TC05 boundary: quantity 0 invalid", "Pen", "0", "10",
     "ERROR: Requested quantity must be at least 1."),
    ("TC06 boundary: quantity 1000 valid", "Pen", "1000", "1000",
     "APPROVED: Pen x1000 fulfilled, 0 unfulfilled."),
    ("TC07 boundary: quantity 1001 invalid", "Pen", "1001", "5000",
     "ERROR: Requested quantity must not exceed 1000."),
    ("TC08 invalid input: non-numeric quantity", "Pen", "abc", "10",
     "ERROR: Requested quantity must be a whole number."),
    ("TC09 invalid input: negative stock", "Pen", "2", "-3",
     "ERROR: Stock cannot be negative."),
    ("TC10 invalid input: blank item name", "   ", "2", "10",
     "ERROR: Item name is required."),
]

# Extra defect-probing inputs (also part of the common suite, documented in the report)
DEFECT_CASES = [
    ("TC11 underscore digit separator must be rejected", "Pen", "1_000", "5000",
     "ERROR: Requested quantity must be a whole number."),
    ("TC12 Unicode digit must be rejected", "Pen", "٣", "10",
     "ERROR: Requested quantity must be a whole number."),
]

ALL_CASES = CASES + DEFECT_CASES


@pytest.mark.parametrize("case_id,item,requested,stock,expected", ALL_CASES,
                         ids=[c[0] for c in ALL_CASES])
def test_case(case_id, item, requested, stock, expected):
    assert check_order(item, requested, stock) == expected


def test_repeated_operations_are_stable():
    """Repeated identical calls return the same result (no hidden state)."""
    results = {check_order("Pen", "12", "10") for _ in range(5)}
    assert results == {"PARTIAL: Pen x10 fulfilled, 2 unfulfilled."}
