"""K6 part 2: the same scan with a cheap question first (does the text hold one of the six words at all?). Same files, same pattern,
same answer; how long does each part take? Prints counts, times and file names of hits only. Skips secrets/, data/, logs/ as the start does."""
import os, sys, time
sys.path.insert(0, "D:/ApexOptions"); sys.dont_write_bytecode = True
import run_apex as ra
R = "D:/ApexOptions"; W = ("api_key", "apikey", "api_secret", "apisecret", "session_token", "sessiontoken")
n = m = size = both = differ = 0; rd = quick = slow = 0.0; hits = []; t0 = time.time(); c = time.thread_time
for dp, dn, fn in os.walk(R):
    rel = os.path.relpath(dp, R); top = rel.split(os.sep)[0]
    if rel != "." and top in ra.SCAN_SKIP: dn[:] = []; continue
    if top in (".venv", "venv") and "site-packages" in dn: dn.remove("site-packages")
    for f in fn:
        if not (f.endswith(ra.SCAN_EXT) or f == ".env" or f.startswith(".env.")): continue
        try:
            a = c()
            with open(os.path.join(dp, f), encoding="utf-8", errors="ignore") as fh: s = fh.read()
            b = c(); low = s.lower(); word = any(w in low for w in W); d = c()
        except Exception: continue
        n += 1; size += len(s); rd += b - a; quick += d - b
        if word:
            m += 1; e = c(); h = ra.credential_hits(s); slow += c() - e
            relf = os.path.normpath(os.path.join(rel, f)).replace(os.sep, "/")
            if any((relf, v) not in ra.SCAN_ALLOW for v in h): hits.append(relf)
        elif n % 97 == 0:                                   # every 97th file without a word: the old way must find nothing either
            both += 1; differ += bool(ra.credential_hits(s))
print(f"{n} files, {size/1e6:.0f} MB: reading {rd:.0f} s, the six words {quick:.0f} s, the pattern on the {m} files that hold a word {slow:.0f} s; processor in all {rd+quick+slow:.0f} s, clock {time.time()-t0:.0f} s")
print(f"hits {len(hits)} {hits[:5]}; {both} files without a word also searched the old way: {differ} differ")
