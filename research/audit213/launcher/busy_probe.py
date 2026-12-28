"""Audit 213 (launcher): the heavy-jobs warning of a live start (run_apex.py:477-488) against the Shadow 24 worker's
own command line (research/audits/doc210/live_bridge.py:306-309). The process list is a stub; the filter is the real one."""
import sys, time, types
sys.path.insert(0, r"D:\ApexOptions")
import run_apex as R
OWN = {1001, 1002, 1003}                                   # feed, engine, gateway as the supervisor knows them
for label, exe in (("system Python", r"C:\Users\x\AppData\Local\Programs\Python\Python313\python.exe"),
                   (".venv", r"D:\ApexOptions\.venv\Scripts\python.exe")):
    rows = [f"1001|{exe} -m apex.feed_breeze", f"1002|{exe} -m apex.engine_main live", f"1003|{exe} -m apex.gateway",
            f"2001|{exe} -B -m research.audits.doc210.live_worker wnsm_1a2b3c4d 1002 D:\\ApexOptions\\data 8780"]
    if label == ".venv":                                   # the redirector's child: same command line, another pid
        rows += [f"30{i}|{r.split('|', 1)[1]}" for i, r in enumerate(rows)]
    fake = lambda *a, **k: types.SimpleNamespace(returncode=0, stdout="\n".join(rows))
    others = R.busy_python(OWN, run=fake)
    heavy = [c for _, c in others or [] if any(k in c for k in ("replay", "pytest", "research", "batch"))]   # run_apex.py:482
    print(f"{label}: other python processes {len(others)}, counted as heavy jobs {len(heavy)}")
    for c in heavy:
        print("   WARNING would list:", c)
t = time.perf_counter()
real = R.busy_python()
print(f"real process query now: {time.perf_counter() - t:.1f} s, {len(real) if real is not None else 'unreadable'} other python processes")
