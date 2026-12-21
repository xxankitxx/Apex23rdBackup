import akit as A, json, sys
rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
pat = sys.argv[2] if len(sys.argv) > 2 else ""
for r in rows:
    if pat in r["name"]: print(A.fmt(r))
