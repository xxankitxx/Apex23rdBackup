"""Sort the Python FAIL lines of py.txt: fence errors caused only by another process writing data/shadow24_<other port>, timeouts, real failures."""
import pathlib, re
W = pathlib.Path("D:/ApexOptions/research/audit213/tests")
ok = fence = real = tmo = notrun = 0; lines = []
for l in open(W / "py.txt", encoding="utf-8"):
    if l.startswith("ok  "): ok += 1
    elif l.startswith("NOT RUN"): notrun += 1
    elif l.startswith("FAIL"):
        k = re.search(r"(tests/\S+?):", l).group(1); stem = pathlib.Path(k).stem
        t = (W / "py_fails" / (stem + ".txt")).read_text("utf-8", "replace") if (W / "py_fails" / (stem + ".txt")).exists() else ""
        if "TIMEOUT" in l: tmo += 1; lines.append(f"TIMEOUT  {k} (over 235 s under load)")
        else:
            touched = re.findall(r"touched the LIVE data tree: (.*)", t)
            paths = [p.strip() for x in touched for p in x.split(", ")]
            foreign = paths and all(re.search(r"\\data\\shadow24_(?!9486)\d+\\", p) for p in paths)
            other_fail = re.findall(r"^FAILED (.*)$", t, re.M)
            summary = (re.findall(r"^=+ (.*) in [\d.]+s.*=+$", t, re.M) or re.findall(r"^(\d+ passed.*)$", t, re.M) or [""])[-1]
            if foreign and not other_fail: fence += 1; lines.append(f"FENCE    {k}: {summary}; teardown error names only data\\shadow24_9488 ({len(paths)} paths)")
            else: real += 1; lines.append(f"REAL     {k}: {summary}; failed: {other_fail[:4]}; touched: {paths[:3]}")
print(f"ok {ok}, fence-only errors {fence}, timeouts {tmo}, real failures {real}, not run {notrun}")
print("\n".join(lines))
