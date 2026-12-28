"""Every node test once, one at a time, 60 s each. Writes node_tests.txt."""
import subprocess, sys, time, pathlib, json
R = pathlib.Path(__file__).resolve().parents[4]; W = R / "research/ui30/break/K6"
skip = {"live187_flicker_measure.cjs", "live_card_25dec_states.js"}
L = [R / 'tests' / x for x in sys.argv[2:]] or sorted(list((R / "tests").glob("*.cjs")) + list((R / "tests/js").glob("*.js")))
out = open(W / (sys.argv[1] if len(sys.argv) > 1 else "node_tests.txt"), "w", encoding="utf-8")
for p in L:
    if p.name in skip: continue
    t = time.time()
    try:
        r = subprocess.run(["node", str(p.relative_to(R))], cwd=R, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
        code, tail = r.returncode, " | ".join((r.stdout + r.stderr).strip().splitlines()[-2:])[-300:]
    except subprocess.TimeoutExpired: code, tail = "TIMEOUT", ""
    out.write(f"{'ok  ' if code == 0 else 'FAIL'} {code} {time.time()-t:5.1f}s {p.name}: {tail}\n"); out.flush()
out.write("done\n")
