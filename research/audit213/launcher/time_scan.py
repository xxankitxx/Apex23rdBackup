"""Audit 213 (launcher): time run_apex.scan_credentials on the real tree, read-only.
One pass of the REAL function; open() and credential_hits() are wrapped only to record per-file size and time."""
import builtins, collections, json, os, sys, time
ROOT = r"D:\ApexOptions"
OUT = os.path.join(ROOT, "research", "audit213", "launcher", sys.argv[1] if len(sys.argv) > 1 else "scan_timing.json")
sys.path.insert(0, ROOT)
import run_apex as R

cur = {"path": None}
rows = []                                   # (relative path, characters, seconds inside credential_hits)
def my_open(path, *a, **k):
    cur["path"] = path
    return builtins.open(path, *a, **k)
orig = R.credential_hits
def my_hits(text):
    t = time.perf_counter()
    out = orig(text)
    rows.append((os.path.relpath(cur["path"], R.ROOT).replace(os.sep, "/"), len(text), time.perf_counter() - t, len(out)))
    return out
R.open = my_open
R.credential_hits = my_hits
t0 = time.perf_counter()
leaks = R.scan_credentials(R.ROOT)
total = time.perf_counter() - t0
top = collections.defaultdict(lambda: [0, 0, 0.0])
sub = collections.defaultdict(lambda: [0, 0, 0.0])
for rel, n, dt, _ in rows:
    p = rel.split("/")
    for d, key in ((top, p[0] if len(p) > 1 else "."), (sub, "/".join(p[:3]) if len(p) > 3 else "/".join(p[:-1]) or ".")):
        d[key][0] += 1; d[key][1] += n; d[key][2] += dt
res = {"python": sys.executable, "total_s": round(total, 1), "files": len(rows), "chars": sum(r[1] for r in rows),
       "hits_s": round(sum(r[2] for r in rows), 1), "leak_files": leaks,
       "top": {k: [v[0], v[1], round(v[2], 1)] for k, v in sorted(top.items(), key=lambda kv: -kv[1][1])},
       "sub": {k: [v[0], v[1], round(v[2], 1)] for k, v in sorted(sub.items(), key=lambda kv: -kv[1][1])[:40]},
       "venv_files": [r[0] for r in rows if r[0].startswith(".venv/")][:60],
       "venv_count": sum(1 for r in rows if r[0].startswith(".venv/")),
       "biggest": sorted(([r[1], r[0], round(r[2], 2)] for r in rows), reverse=True)[:25]}
with builtins.open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1)
print("total seconds", res["total_s"], "files", res["files"], "chars", res["chars"], "inside pattern", res["hits_s"])
print("leak files:", leaks)
