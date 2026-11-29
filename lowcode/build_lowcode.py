"""Builds the low-code (spreadsheet) implementation of the SAME order-check feature.

Each row is one request. Columns B-C are inputs; the grey helper columns and the
output column apply the same rules as the code-based version (see README).
Run:  python3 lowcode/build_lowcode.py   -> lowcode/order_checker_lowcode.xlsx
"""
import os

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "order_checker_lowcode.xlsx")

# Same 12 cases as tests/test_orderchecker.py. Numbers are stored as numbers and
# text as text, which is how a spreadsheet stores typed input.
CASES = [
    ("TC01", "Pen", 3, 10, "APPROVED: Pen x3 fulfilled, 0 unfulfilled."),
    ("TC02", "Pen", 10, 10, "APPROVED: Pen x10 fulfilled, 0 unfulfilled."),
    ("TC03", "Pen", 12, 10, "PARTIAL: Pen x10 fulfilled, 2 unfulfilled."),
    ("TC04", "Pen", 1, 0, "REJECTED: Pen is out of stock, 1 unfulfilled."),
    ("TC05", "Pen", 0, 10, "ERROR: Requested quantity must be at least 1."),
    ("TC06", "Pen", 1000, 1000, "APPROVED: Pen x1000 fulfilled, 0 unfulfilled."),
    ("TC07", "Pen", 1001, 5000, "ERROR: Requested quantity must not exceed 1000."),
    ("TC08", "Pen", "abc", 10, "ERROR: Requested quantity must be a whole number."),
    ("TC09", "Pen", 2, -3, "ERROR: Stock cannot be negative."),
    ("TC10", "   ", 2, 10, "ERROR: Item name is required."),
    ("TC11", "Pen", "1_000", 5000, "ERROR: Requested quantity must be a whole number."),
    ("TC12", "Pen", "٣", 10, "ERROR: Requested quantity must be a whole number."),
]

HEADERS = [
    "ID", "Item (input)", "Requested (input)", "Stock (input)", "Expected output",
    "Item OK?", "Requested whole number?", "Stock whole number?",
    "First error", "Decision", "Fulfilled", "Unfulfilled", "Observed output", "Result",
]

HELPER_FILL = PatternFill("solid", fgColor="E7E6E6")
INPUT_FILL = PatternFill("solid", fgColor="FFF2CC")
HEAD_FILL = PatternFill("solid", fgColor="4472C4")


def row_formulas(r):
    """Spreadsheet rules for row r. Mirrors validate -> decide -> format."""
    return {
        # IF() guards stop ISNUMBER/INT from throwing #VALUE! on text input.
        "F": f'=LEN(TRIM(B{r}))>0',
        "G": f'=IF(ISNUMBER(C{r}),C{r}=INT(C{r}),FALSE)',
        "H": f'=IF(ISNUMBER(D{r}),D{r}=INT(D{r}),FALSE)',
        "I": (f'=IF(NOT(F{r}),"Item name is required.",'
              f'IF(NOT(G{r}),"Requested quantity must be a whole number.",'
              f'IF(C{r}<1,"Requested quantity must be at least 1.",'
              f'IF(C{r}>1000,"Requested quantity must not exceed 1000.",'
              f'IF(NOT(H{r}),"Stock must be a whole number.",'
              f'IF(D{r}<0,"Stock cannot be negative.",""))))))'),
        "J": f'=IF(I{r}<>"","ERROR",IF(C{r}<=D{r},"APPROVED",IF(D{r}=0,"REJECTED","PARTIAL")))',
        "K": f'=IF(I{r}<>"",0,MIN(C{r},D{r}))',
        "L": f'=IF(I{r}<>"",0,C{r}-K{r})',
        "M": (f'=IF(I{r}<>"","ERROR: "&I{r},'
              f'IF(J{r}="APPROVED","APPROVED: "&TRIM(B{r})&" x"&K{r}&" fulfilled, 0 unfulfilled.",'
              f'IF(J{r}="PARTIAL","PARTIAL: "&TRIM(B{r})&" x"&K{r}&" fulfilled, "&L{r}&" unfulfilled.",'
              f'"REJECTED: "&TRIM(B{r})&" is out of stock, "&L{r}&" unfulfilled.")))'),
        "N": f'=IF(M{r}=E{r},"PASS","FAIL")',
    }


def build():
    wb = Workbook()
    ws = wb.active
    ws.title = "Tests"

    ws.append(HEADERS)
    for col in range(1, len(HEADERS) + 1):
        c = ws.cell(row=1, column=col)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = HEAD_FILL
        c.alignment = Alignment(wrap_text=True, vertical="center")

    for i, (cid, item, req, stock, expected) in enumerate(CASES, start=2):
        ws.cell(row=i, column=1, value=cid)
        ws.cell(row=i, column=2, value=item)
        ws.cell(row=i, column=3, value=req)
        ws.cell(row=i, column=4, value=stock)
        ws.cell(row=i, column=5, value=expected)
        for col_letter, formula in row_formulas(i).items():
            ws[f"{col_letter}{i}"] = formula
        for col in ("B", "C", "D"):
            ws[f"{col}{i}"].fill = INPUT_FILL
        for col in ("F", "G", "H", "I", "J", "K", "L"):
            ws[f"{col}{i}"].fill = HELPER_FILL

    widths = {"A": 8, "B": 14, "C": 14, "D": 12, "E": 52, "F": 10, "G": 14,
              "H": 14, "I": 40, "J": 12, "K": 11, "L": 12, "M": 58, "N": 9}
    for col, w in widths.items():
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "B2"

    # Summary cell: count of passing rows.
    last = len(CASES) + 1
    ws.cell(row=last + 2, column=4, value="Passed:").font = Font(bold=True)
    ws.cell(row=last + 2, column=5, value=f'=COUNTIF(N2:N{last},"PASS")&" of "&COUNTA(A2:A{last})')

    wb.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    build()
