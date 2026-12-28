"""Audit 213 "tests": for each changed test file, the older copy under research/ CLOSEST to the file now
(fewest changed lines), so the diff shows what was changed after the last known state. Writes diffs2/."""
import difflib, os, pathlib, time
R = pathlib.Path(__file__).resolve().parents[3]; W = R / "research/audit213/tests"; D = W / "diffs2"; D.mkdir(exist_ok=True)
CUT = time.mktime((2026, 12, 26, 10, 20, 0, 0, 0, -1))
files = [l.strip() for l in open(R / "research/audit213/changed_files.txt", encoding="utf-8") if l.startswith("tests/") and "fixtures" not in l]
names = {pathlib.PurePosixPath(f).name for f in files}; copies = {n: [] for n in names}
for root, dirs, fs in os.walk(R / "research"):
    if "audit213" in root.replace("\\", "/").split("/"): dirs[:] = []; continue
    for f in fs:
        if f in copies: copies[f].append(pathlib.Path(root) / f)
out = open(W / "closest_index.txt", "w", encoding="utf-8")
for f in files:
    n = pathlib.PurePosixPath(f).name; cur = (R / f).read_text("utf-8", "replace").replace("\r\n", "\n").splitlines()
    best = None; seen = {}
    for p in copies[n]:
        if p.stat().st_mtime >= CUT: continue
        b = p.read_text("utf-8", "replace").replace("\r\n", "\n")
        if b in seen: continue
        seen[b] = p
        d = [x for x in difflib.unified_diff(b.splitlines(), cur, lineterm="", n=0) if x[:1] in "+-" and x[:3] not in ("+++", "---")]
        if best is None or len(d) < best[0]: best = (len(d), p, b)
    if best is None: out.write(f"{f}: no older copy\n"); continue
    k, p, b = best
    d = list(difflib.unified_diff(b.splitlines(), cur, "before:" + p.relative_to(R).as_posix(), "now:" + f, lineterm="", n=1))
    (D / (n + ".diff")).write_text("\n".join(d), "utf-8")
    out.write(f"{f}: closest {p.relative_to(R).as_posix()} ({time.strftime('%d %b %H:%M', time.localtime(p.stat().st_mtime))}), {k} changed lines, {len(seen)} distinct older versions\n")
out.close(); print(open(W / "closest_index.txt", encoding="utf-8").read())
