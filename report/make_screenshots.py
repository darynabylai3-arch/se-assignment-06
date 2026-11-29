"""Render real evidence (command output, the fix diff, the spreadsheet values)
into PNG screenshots for report.html. Run from the repo root:
    python3 report/make_screenshots.py
"""
import html, os, re, subprocess
import openpyxl
import formulas

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(ROOT, "report", "evidence")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

PAGE = """<!doctype html><meta charset=utf-8><style>
body{margin:0;background:#1e1e1e;font-family:Menlo,Consolas,monospace;}
.bar{background:#3c3c3c;color:#ddd;padding:8px 14px;font:13px Helvetica,Arial,sans-serif;}
pre{margin:0;padding:14px 16px;color:#e6e6e6;font-size:14px;line-height:1.35;white-space:pre-wrap;}
.grn{color:#7ee787}.red{color:#ff7b72}
</style><div class=bar>{title}</div><pre>{body}</pre>"""

def colorize(text):
    out = []
    for line in html.escape(text).splitlines():
        if re.search(r"FAIL|failed", line) or line.startswith("-"):
            cls = "red"
        elif re.search(r"PASS|passed|TOTAL PASS", line) or line.startswith("+"):
            cls = "grn"
        else:
            cls = ""
        out.append(f'<span class="{cls}">{line}</span>' if cls else line)
    return "\n".join(out)

def shot(name, title, text, width, height):
    page = os.path.join(EV, name + ".html")
    png = os.path.join(EV, name + ".png")
    with open(page, "w", encoding="utf8") as f:
        f.write(PAGE.replace("{title}", html.escape(title)).replace("{body}", colorize(text)))
    subprocess.run([CHROME, "--headless", "--disable-gpu", f"--window-size={width},{height}",
                    f"--screenshot={png}", "file://" + page],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    os.remove(page)
    print("wrote", png)

def read(name):
    with open(os.path.join(EV, name), encoding="utf8") as f:
        return f.read()

# 1. terminal captures of real command output
shot("shot_pytest", "Terminal: pytest, final v2 and baseline v1 (real output)",
     read("pytest_output.txt"), 980, 430)
shot("shot_cli", "Terminal: CLI runs of the final code-based version (real output)",
     read("cli_output.txt"), 980, 330)
shot("shot_bandit", "Terminal: bandit SAST scan (real output)",
     read("bandit_output.txt"), 980, 260)
shot("shot_lowcode", "Terminal: spreadsheet recalculation with the formulas engine (real output)",
     read("lowcode_output.txt"), 980, 330)
shot("shot_diff", "Diff: the fix from baseline v1 to final v2 (git diff)",
     read("fix_diff.txt"), 980, 520)

# 2. spreadsheet as a rendered table: values come from the recalculated workbook
xl = formulas.ExcelModel().loads(os.path.join(ROOT, "lowcode", "order_checker_lowcode.xlsx")).finish()
sol = xl.calculate()
def val(cell):
    for k, v in sol.items():
        if k.upper().endswith(f"TESTS'!{cell}"):
            return str(v.value[0, 0])
    return ""
wb = openpyxl.load_workbook(os.path.join(ROOT, "lowcode", "order_checker_lowcode.xlsx"))
ws = wb["Tests"]
cols = ["A", "B", "C", "D", "J", "K", "L", "M", "N"]
head = ["ID", "Item", "Requested", "Stock", "Decision", "Fulfilled", "Unfulfilled", "Observed output", "Result"]
rows = []
for r in range(2, 14):
    cells = []
    for c in cols:
        raw = ws[f"{c}{r}"].value
        cells.append(val(f"{c}{r}") if isinstance(raw, str) and raw.startswith("=") else str(raw))
    rows.append(cells)
th = "".join(f"<th>{html.escape(h)}</th>" for h in head)
trs = "".join("<tr>" + "".join(
    f'<td class="{"ok" if c == "PASS" else ""}">{html.escape(c)}</td>' for c in r) + "</tr>" for r in rows)
sheet = f"""<!doctype html><meta charset=utf-8><style>
body{{margin:0;font-family:Helvetica,Arial,sans-serif;background:#fff}}
.bar{{background:#217346;color:#fff;padding:8px 14px;font-size:13px}}
table{{border-collapse:collapse;font-size:12.5px;margin:10px}}
th{{background:#4472c4;color:#fff;padding:5px 7px;text-align:left}}
td{{border:1px solid #ccc;padding:4px 7px;white-space:nowrap}}
td.ok{{color:#217346;font-weight:700}}
</style><div class=bar>order_checker_lowcode.xlsx · sheet "Tests" (values after recalculation; formulas in columns F–N)</div>
<table><tr>{th}</tr>{trs}</table>"""
page = os.path.join(EV, "sheet.html")
with open(page, "w", encoding="utf8") as f:
    f.write(sheet)
subprocess.run([CHROME, "--headless", "--disable-gpu", "--window-size=1280,420",
                f"--screenshot={os.path.join(EV, 'shot_sheet.png')}", "file://" + page],
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
os.remove(page)
print("wrote", os.path.join(EV, "shot_sheet.png"))
