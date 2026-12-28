"""Audit 213 "tests": for each test file changed since Sat 26 Dec 10:20, find the newest older copy
(git HEAD when tracked, else the newest copy under research/ made before the cut) and write a unified diff.
Read-only outside research/audit213/tests/."""
import difflib, hashlib, os, pathlib, subprocess, sys, time
R = pathlib.Path(__file__).resolve().parents[3]; W = R / "research/audit213/tests"; D = W / "diffs"; D.mkdir(exist_ok=True)
CUT = time.mktime((2026, 12, 26, 10, 20, 0, 0, 0, -1))
files = [l.strip() for l in open(R / "research/audit213/changed_files.txt", encoding="utf-8") if l.startswith("tests/")]
tracked = set(subprocess.run(["git", "ls-files", "tests"], cwd=R, capture_output=True, text=True).stdout.split())
# index every copy under research/ by file name once
names = {pathlib.PurePosixPath(f).name for f in files}
copies = {n: [] for n in names}
for root, dirs, fs in os.walk(R / "research"):
    if "audit213" in root.replace("\\", "/").split("/"): dirs[:] = []; continue
    for f in fs:
        if f in copies: copies[f].append(pathlib.Path(root) / f)
sha = lambda b: hashlib.sha1(b).hexdigest()[:10]
out = open(W / "before_index.txt", "w", encoding="utf-8")
for f in files:
    cur = (R / f).read_bytes(); n = pathlib.PurePosixPath(f).name
    mt = time.strftime("%d %b %H:%M", time.localtime((R / f).stat().st_mtime))
    line = f"{f} | now {mt} {len(cur)}b {sha(cur)} | "
    base = None; label = ""
    if f in tracked:
        head = subprocess.run(["git", "show", "HEAD:" + f], cwd=R, capture_output=True).stdout
        line += f"HEAD {len(head)}b {sha(head)} | "
    cands = []
    for p in copies[n]:
        if "fixtures" in f and "fixtures" not in p.as_posix(): continue
        st = p.stat()
        if st.st_mtime < CUT: cands.append((st.st_mtime, p))
    cands.sort()
    same = [p for _, p in cands if p.read_bytes() == cur]
    if cands:
        m, p = cands[-1]; base = p.read_bytes(); label = p.relative_to(R).as_posix()
        line += f"newest copy {time.strftime('%d %b %H:%M', time.localtime(m))} {len(base)}b {sha(base)} {label} | copies {len(cands)} identical-to-now {len(same)}"
    elif f in tracked:
        base = head; label = "git HEAD"; line += "no research copy; using HEAD"
    else:
        line += "NO OLDER COPY (new file)"
    out.write(line + "\n")
    if base is not None:
        a = base.decode("utf-8", "replace").splitlines(); b = cur.decode("utf-8", "replace").splitlines()
        d = list(difflib.unified_diff(a, b, "before:" + label, "now:" + f, lineterm="", n=2))
        (D / (n + ".diff")).write_text("\n".join(d), "utf-8")
        add = sum(1 for x in d if x.startswith("+") and not x.startswith("+++")); rem = sum(1 for x in d if x.startswith("-") and not x.startswith("---"))
        out.write(f"      diff +{add} -{rem}\n")
    if f in tracked and cands:
        a = head.decode("utf-8", "replace").splitlines(); b = cur.decode("utf-8", "replace").splitlines()
        d = list(difflib.unified_diff(a, b, "HEAD", "now:" + f, lineterm="", n=2))
        (D / (n + ".head.diff")).write_text("\n".join(d), "utf-8")
        add = sum(1 for x in d if x.startswith("+") and not x.startswith("+++")); rem = sum(1 for x in d if x.startswith("-") and not x.startswith("---"))
        out.write(f"      vs HEAD +{add} -{rem}\n")
out.close()
print(open(W / "before_index.txt", encoding="utf-8").read())
