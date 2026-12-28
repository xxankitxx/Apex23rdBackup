"""prints source lines of the panel list by row number: py -3.13 -X utf8 src_rows.py 6 28 ..."""
import pathlib, sys
here = pathlib.Path("D:/ApexOptions/research/ui30/check/panels_work")
want = {int(x) for x in sys.argv[1:]}
no = 0
for f in sorted(here.glob("rows_*.txt")):
    for n, ln in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        if not ln.strip() or ln.startswith("#"): continue
        no += 1
        if no in want: print(f"[{no}] {f.name[:6]}:{n}: {ln}\n")
