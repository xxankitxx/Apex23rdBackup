"""24 Dec, owner "ok": 1 and 10 Dec, whole engine, the four live fixes off and on. Private folders only; code frozen."""
import json, os, shutil, subprocess, sys, time
from pathlib import Path
R = Path("D:/ApexOptions"); B = R/"data/replay/batch/fixes24dec"; CODE = B/"code"; L = R/"data/learning"
def w(p, d): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(d), "utf8")
def j(p): return json.loads(Path(p).read_bytes())
if len(sys.argv) > 2:                                   # worker: tape, "on"/"off"
    sys.path.insert(0, str(CODE)); sys.dont_write_bytecode = True
    from apex import config
    assert str(CODE).lower() in str(Path(config.__file__).resolve()).lower().replace("/", "\\") and "fixes24dec" in str(config.DATA_DIR)
    config.LIVE_FIXES_FROM = "2026-01-01" if sys.argv[2] == "on" else "9999-12-31"
    from apex import replay_fast
    sys.argv = ["apex.replay_fast", sys.argv[1]]; replay_fast.main(); print("WORKER DONE", flush=True); sys.exit(0)
if not CODE.exists():
    shutil.copytree(R/"apex", CODE/"apex", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
ps = []
for n, (day, fx) in enumerate((d, f) for d in ("2026-12-01", "2026-12-10") for f in ("off", "on")):
    run = B/f"{day}_{fx}"; shutil.rmtree(run, ignore_errors=True); prev = lambda z: {k: v for k, v in z.items() if k < day}
    w(run/"learning/state.json", dict(champion="conductor", registered="2026-10-17", champion_since="2026-10-17", gates=[], retired=[], candidates={}, log=[]))
    w(run/"learning/day_levels.json", prev(j(L/"day_levels.json"))); shutil.copy2(L/"defects.json", run/"learning/defects.json")
    c = j(L/"clock_norms.json"); c["days"] = prev(c["days"]); w(run/"learning/clock_norms.json", c)
    b = j(L/"noise_band.json"); b["days"] = {day: b["days"][day]} if day in b["days"] else {}; b.pop("next", None); w(run/"learning/noise_band.json", b)
    (run/"learning/days.jsonl").write_text("".join(x + "\n" for x in (L/"days.jsonl").read_text("utf8").splitlines() if x.strip() and json.loads(x)["day"] < day), "utf8")
    w(run/"summit/ranges.json", prev({**j(R/"research/rest17dec/ranges/ranges.json"), **j(R/"data/summit/ranges.json")}))
    env = {k: v for k, v in os.environ.items() if not k.startswith("APEX_")}
    env.update(APEX_FAST="1", APEX_DATA=str(run), APEX_RESEARCH=str(R/"data/research"), APEX_PORT=str(31210 + 10*n), APEX_PAIR_FROM="2026-12-01",
               APEX_RULE_TODAY="1", APEX_POOL_ASOF="2026-12-24", APEX_PRIOR_LEVELS=str(run/"learning/day_levels.json"), PYTHONIOENCODING="utf8", PYTHONUNBUFFERED="1",
               OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
    o = open(run/"worker.log", "w", encoding="utf8")
    ps.append((run.name, time.time(), subprocess.Popen([sys.executable, "-B", __file__, str(R/f"data/ticks/{day}.jsonl.gz"), fx], cwd=CODE, env=env, stdout=o, stderr=subprocess.STDOUT)))
bad = 0
for name, t0, p in ps: rc = p.wait(); bad |= rc != 0; print(name, "exit", rc, f"{(time.time()-t0)/60:.0f} min", flush=True)
sys.exit(int(bad))
