"""Audit 213 "tests": one tally of both runs on the global interpreter (py_global.txt, py2.txt)."""
import pathlib, re
W = pathlib.Path(__file__).resolve().parent; best = {}; notrun = []; rank = {"clean": 0, "fence": 1, "timeout": 2, "real": 3}
def kind(code, tail, stem):
    if code == "0": return "clean"
    if code == "TIMEOUT": return "timeout"
    return "fence" if re.search(r"\d+ passed", tail) and " failed" not in tail and re.search(r"\b1 error\b", tail) else "real"
for name in ("py_global.txt", "py2.txt"):
    p = W / name
    if not p.exists(): continue
    for l in p.read_text("utf-8").splitlines():
        m = re.match(r"(?:ok  |FAIL|none) (\S+)\s+\d+s (?:\S+\s+)?(tests/\S+?\.py): (.*)", l)
        if m:
            k = kind(m.group(1), m.group(3), m.group(2)); f = m.group(2)
            if f not in best or rank[k] < rank[best[f]]: best[f] = k
        m = re.match(r"NOT RUN \(deadline [\d:]+\) (\S+) (tests/\S+)", l)
        if m: notrun.append((m.group(1), m.group(2)))
c = {k: sorted(f for f, v in best.items() if v == k) for k in rank}
print(f"files run on global: {len(best)} | clean {len(c['clean'])} | every case passes, fence error only {len(c['fence'])} | timeout {len(c['timeout'])} | real {len(c['real'])}")
for k in ("fence", "timeout", "real"): print(k, ":", " ".join(pathlib.Path(f).stem for f in c[k]))
g = {}
for a, f in notrun: g.setdefault(a, []).append(pathlib.Path(f).stem)
print("not run at the deadline:", {a: len(v) for a, v in g.items()}, "total", len(notrun))
