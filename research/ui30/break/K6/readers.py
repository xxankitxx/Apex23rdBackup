"""K6 part 3: every research script that reads the observer's day file (and the minute lines), run on two day files made
from the SAME ten recorded minutes by yesterday's and by today's observer. The scripts' own text, with the paths changed
to scratch copies; nothing is written into the project. Usage: readers.py SCRATCH"""
import os, re, subprocess, sys, pathlib, difflib
SP = pathlib.Path(sys.argv[1]); R = pathlib.Path("D:/ApexOptions")
W = SP / "k6" / "readers"; W.mkdir(parents=True, exist_ok=True)
A = "research/live24dec/agents/"
PY = ["research/live23dec/L/ev23.py"] + [A + x for x in ("01_work/count_rule.py", "01_work/flat_call.py", "01_work/stages.py", "02_work/partB.py", "02_work/stages.py",
      "04_work/episodes.py", "04_work/evidence.py", "04_work/factors.py", "04_work/match.py", "05_work/evid.py", "19_work/ev.py", "19_work/ev2.py", "20_work/t6.py")]
JS = [A + "03_work/%s.cjs" % x for x in ("a", "b", "c", "d", "e", "race")]
readings = (SP / "k6/run2/data/paper/readings_2026-12-24_9466.jsonl").as_posix()
def run(f, tag):
    src = (R / f).read_text("utf-8")
    ev = (SP / f"k6/obs/{tag}1/evidence/2026-12-24.jsonl").as_posix()
    src = re.sub(r"R\+(['\"])data/evidence/2026-12-2[34]\.jsonl\1", f"'{ev}'", src)
    src = re.sub(r"(D:/ApexOptions/)?data/evidence/(2026-12-2[34]|\{[dD]\})\.jsonl", ev, src)
    src = re.sub(r"R\+(['\"])data/paper/readings_2026-12-24\.jsonl\1", f"'{readings}'", src)
    src = re.sub(r"data/paper/readings_\{D\}\.jsonl", readings, src)
    src = src.replace("D:/ApexOptions/research/live24dec/agents/04_work/idx_p2.json", (W / f"idx_{tag}.json").as_posix())
    assert ev in src, f
    p = W / f"{tag}_{f.replace('/', '_')}"; p.write_text(src, "utf-8")
    cmd = [sys.executable, "-B", str(p)] if f.endswith(".py") else ["node", str(p)]
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONPATH=str((R / f).parent))
    try: r = subprocess.run(cmd, cwd=R, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=110, env=env)
    except subprocess.TimeoutExpired: return "TIMEOUT", ""
    return r.returncode, (r.stdout + ("\n[err] " + r.stderr.strip().splitlines()[-1] if r.returncode and r.stderr.strip() else "")).replace(ev, "FILE").replace(f"{tag}_", "").replace(f"idx_{tag}", "idx")
for f in PY + JS:
    (co, o), (cn, n) = run(f, "old"), run(f, "new")
    d = [x for x in difflib.unified_diff(o.splitlines(), n.splitlines(), lineterm="", n=0) if not x.startswith(("---", "+++", "@@"))]
    print(f"{f}: old exit {co}, {len(o)} chars | new exit {cn}, {len(n)} chars | {'SAME' if o == n else str(len(d)) + ' lines differ'}", flush=True)
    for x in d[:6]: print("     ", x[:230])
    if co or cn: print("     last line:", (n.strip().splitlines() or ["-"])[-1][:230])
