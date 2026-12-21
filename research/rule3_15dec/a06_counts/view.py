import a6, sys
d = a6.done()
pre = sys.argv[1] if len(sys.argv) > 1 else ""
key = sys.argv[2] if len(sys.argv) > 2 else "name"
rows = [r for n, r in d.items() if any(n.startswith(p) for p in pre.split(","))]
if key == "money": rows.sort(key=lambda r: -r["all36"]["end"])
for r in rows[: int(sys.argv[3]) if len(sys.argv) > 3 else 999]: print(a6.show(r))
