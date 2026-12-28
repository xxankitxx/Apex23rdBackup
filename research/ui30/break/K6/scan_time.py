"""K6 part 2: the start's own scan for keys (run_apex.scan_credentials, a GO / NO-GO line of the preflight) on the whole folder as it
stands: is it clean, and how long does it take? Same walk, same pattern, same allow list. Prints file names of hits only, never a
value. Never opens secrets/, data/ or logs/ (the scan skips them too)."""
import os, sys, time, collections
sys.path.insert(0, "D:/ApexOptions"); sys.dont_write_bytecode = True
import run_apex as ra
R = "D:/ApexOptions"; T = collections.defaultdict(lambda: [0, 0, 0.0, 0.0]); hits = []; t0 = time.time(); last = t0
for dp, dn, fn in os.walk(R):
    rel = os.path.relpath(dp, R); top = rel.split(os.sep)[0]
    if rel != "." and top in ra.SCAN_SKIP: dn[:] = []; continue
    if top in (".venv", "venv") and "site-packages" in dn: dn.remove("site-packages")
    key = "/".join(rel.split(os.sep)[:2])
    for f in fn:
        if not (f.endswith(ra.SCAN_EXT) or f == ".env" or f.startswith(".env.")): continue
        w, c = time.perf_counter(), time.thread_time()
        try:
            with open(os.path.join(dp, f), encoding="utf-8", errors="ignore") as fh: s = fh.read()
            relf = os.path.normpath(os.path.join(rel, f)).replace(os.sep, "/")
            if any((relf, v) not in ra.SCAN_ALLOW for v in ra.credential_hits(s)): hits.append(relf); print("HIT", relf, flush=True)
        except Exception: continue
        a = T[key]; a[0] += 1; a[1] += len(s); a[2] += time.thread_time() - c; a[3] += time.perf_counter() - w
        if time.time() - last > 60: last = time.time(); print(f"{time.strftime('%H:%M:%S')} {sum(x[0] for x in T.values())} files, {sum(x[1] for x in T.values())/1e6:.0f} MB", flush=True)
tot = [sum(x[i] for x in T.values()) for i in range(4)]
print(f"all: {tot[0]} files, {tot[1]/1e6:.0f} MB, processor {tot[2]:.0f} s, clock {time.time()-t0:.0f} s, files with a key-shaped string: {len(hits)}")
for k, a in sorted(T.items(), key=lambda x: -x[1][2])[:14]: print(f"  {k}: {a[0]} files, {a[1]/1e6:.0f} MB, processor {a[2]:.1f} s, clock {a[3]:.0f} s")
