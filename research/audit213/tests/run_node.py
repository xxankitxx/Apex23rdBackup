"""Audit 213, key "tests": every node test once (the node part of research/ui30/final/run_all.py).
Writes only into research/audit213/tests/. Starts no engine, replay or gateway.
  py -3.13 research/audit213/tests/run_node.py            -> node.txt  (all files)
  py -3.13 research/audit213/tests/run_node.py F1 F2 ...  -> node_again.txt (named files)"""
import pathlib, subprocess, sys, time
R = pathlib.Path(__file__).resolve().parents[3]; W = R / "research/audit213/tests"
SKIP_NODE = {"live187_flicker_measure.cjs", "live_card_25dec_states.js"}   # helpers, not tests (K6)

L = [R / x for x in sys.argv[1:]] or sorted(list((R / "tests").glob("*.cjs")) + list((R / "tests/js").glob("*.js")))
out = open(W / ("node_again.txt" if sys.argv[1:] else "node.txt"), "w", encoding="utf-8")
(W / "node_fails").mkdir(exist_ok=True)
for p in L:
    if p.name in SKIP_NODE: continue
    t = time.time()
    try:
        r = subprocess.run(["node", str(p.relative_to(R))], cwd=R, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240)
        code, full = r.returncode, (r.stdout + r.stderr)
        tail = " | ".join(full.strip().splitlines()[-2:])[-300:]
    except subprocess.TimeoutExpired:
        code, tail, full = "TIMEOUT", "", ""
    out.write(f"{'ok  ' if code == 0 else 'FAIL'} {code} {time.time()-t:5.1f}s {p.name}: {tail}\n"); out.flush()
    if code != 0: (W / "node_fails" / (p.name + ".txt")).write_text(full[-8000:], "utf-8")
out.write("done\n"); out.close()
