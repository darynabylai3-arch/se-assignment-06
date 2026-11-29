"""Recalculate lowcode/order_checker_lowcode.xlsx with the `formulas` engine and
report observed output vs expected for every row (evidence for the comparison)."""
import os
import sys
import formulas

HERE = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(HERE, "order_checker_lowcode.xlsx")
xl = formulas.ExcelModel().loads(path).finish()
sol = xl.calculate()

def val(cell):
    for k, v in sol.items():
        if k.upper().endswith(f"TESTS'!{cell}"):
            return v.value[0, 0]
    raise KeyError(cell)

passed = 0
for r in range(2, 14):
    observed = str(val(f"M{r}"))
    expected = str(val(f"E{r}"))
    result = str(val(f"N{r}"))
    passed += result == "PASS"
    print(f"{val(f'A{r}')} | expected={expected!r} | observed={observed!r} | {result}")
print(f"TOTAL PASS: {passed}/12")
sys.exit(0 if passed == 12 else 1)
