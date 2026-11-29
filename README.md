# Stock Order Checker – Assignment #06 (Software Engineering)

Author: Abylay Daryn (ID 24B031598). Fictional sample data only.

One feature, two implementations: a request (item, requested quantity, stock) is
approved, partially filled, rejected, or returned as an input error.

## Layout

| Path | Purpose |
|---|---|
| `orderchecker/` | Final code-based implementation (v2): validation, core rules, output |
| `baseline_v1/` | Starting version kept unchanged for comparison (3 known failures) |
| `tests/test_orderchecker.py` | Common test suite (12 cases + repeated-operation test) |
| `lowcode/build_lowcode.py` | Builds the spreadsheet `order_checker_lowcode.xlsx` |
| `lowcode/check_lowcode.py` | Recalculates the spreadsheet with the `formulas` engine and reports PASS/FAIL |
| `report/report.html`, `report/report.pdf` | Submission slides and PDF (PDF: https://github.com/darynabylai3-arch/se-assignment-06/blob/main/report/report.pdf) |

## Run

Requires Python 3. The CLI uses only the standard library.

```bash
python3 -m orderchecker Pen 12 10      # PARTIAL: Pen x10 fulfilled, 2 unfulfilled.
python3 -m orderchecker Pen 0 10       # ERROR: Requested quantity must be at least 1.
```

## Test

```bash
pip install pytest
python3 -m pytest -q tests                       # final: 13 passed
cd baseline_v1 && python3 -m pytest -q ../tests  # baseline: 3 failed, 10 passed
```

Run the baseline from inside `baseline_v1/` so that Python imports that copy.

## Low-code version

```bash
pip install openpyxl formulas
python3 lowcode/build_lowcode.py
python3 lowcode/check_lowcode.py                 # TOTAL PASS: 12/12
```

Open `lowcode/order_checker_lowcode.xlsx` in Excel, LibreOffice or Google Sheets to see the
same results in a spreadsheet app. That manual check is still pending.

## Rules

- Quantity: whole number from 1 to 1000 (ASCII digits, optional leading `-` only).
- Stock: whole number, not negative.
- Item name: required; spaces only counts as blank.
- Approved when requested ≤ stock; partial when 0 < stock < requested; rejected when stock = 0.
