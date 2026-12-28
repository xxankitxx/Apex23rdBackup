"""Closest older copy (under research/, made before Sat 26 Dec 10:20) of each shipped file changed since, and the added lines
that look like debugging or leftovers. Writes src_diffs/."""
import difflib, os, pathlib, re, time
R = pathlib.Path("D:/ApexOptions"); W = R / "research/audit213/tests"; D = W / "src_diffs"; D.mkdir(exist_ok=True)
CUT = time.mktime((2026, 12, 26, 10, 20, 0, 0, 0, -1))
files = [l.strip() for l in open(W / "shipped_changed.txt") if l.strip() and not l.startswith("README") and not l.startswith("requirements")]
names = {pathlib.PurePosixPath(f).name for f in files}; copies = {n: [] for n in names}
for root, dirs, fs in os.walk(R / "research"):
    parts = root.replace("\\", "/").split("/")
    if "audit213" in parts or "audits" in parts: dirs[:] = []; continue
    for f in fs:
        if f in copies: copies[f].append(pathlib.Path(root) / f)
for f in files:
    n = pathlib.PurePosixPath(f).name; cur = (R / f).read_text("utf-8", "replace").replace("\r\n", "\n").splitlines()
    best = None; seen = set()
    for p in copies[n]:
        st = p.stat()
        if st.st_mtime >= CUT or st.st_size < 200: continue
        b = p.read_text("utf-8", "replace").replace("\r\n", "\n")
        if b in seen: continue
        seen.add(b)
        k = sum(1 for x in difflib.unified_diff(b.splitlines(), cur, lineterm="", n=0) if x[:1] in "+-" and x[:3] not in ("+++", "---"))
        if best is None or k < best[0]: best = (k, p, b)
    if best is None: print(f"{f}: no older copy ({len(cur)} lines now)"); continue
    k, p, b = best
    d = list(difflib.unified_diff(b.splitlines(), cur, "before:" + p.relative_to(R).as_posix(), "now:" + f, lineterm="", n=1))
    (D / (n + ".diff")).write_text("\n".join(d), "utf-8")
    add = [x for x in d if x.startswith("+") and not x.startswith("+++")]; rem = [x for x in d if x.startswith("-") and not x.startswith("---")]
    print(f"{f}: +{len(add)} -{len(rem)} vs {p.relative_to(R).as_posix()} ({time.strftime('%d %b %H:%M', time.localtime(p.stat().st_mtime))})")
    for x in add:
        if re.search(r"\bprint\(|console\.(log|debug)|debugger|TODO|FIXME|XXX|HACK|breakpoint\(|pdb|time\.sleep\(", x): print("     ? " + x[:200])
