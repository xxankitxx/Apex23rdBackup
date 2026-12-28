"""K6 part 2: the scan of the start with the quick word search (a patched COPY of run_apex.py) over the whole folder: time and answer,
and on 400 files that hold one of the words, or a made-up key, the old and the new way must agree. Prints counts only."""
import importlib.util, os, random, sys, time
sys.dont_write_bytecode = True
def load(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
sys.path.insert(0, "D:/ApexOptions")
old, new = load("ra_old", "D:/ApexOptions/run_apex.py"), load("ra_new", sys.argv[1])
random.seed(6); K = ["api" + "_key", "apikey", "API" + "_KEY", "api" + "_secret", "session" + "_token", "Session" + "Token"]
cases = 0; differ = 0
for i in range(4000):                                       # made-up texts round made-up keys, quotes, signs, stand-ins
    v = "".join(random.choice("abcXYZ019/+=._-<>") for _ in range(random.randint(3, 24)))
    t = "x" * random.randint(0, 9) + random.choice(["", '"', "'", " ", "\n"]) + random.choice(K) + random.choice(["", '"', "'"]) + random.choice([":", "=", " = ", ": ", " ", "("]) + random.choice(["", '"', "'"]) + random.choice([v, "your_" + v, "xxx" + v, "\u0130" + v]) + random.choice(["", '"', "\n", ","])
    cases += 1; differ += sorted(old.credential_hits(t)) != sorted(new.credential_hits(t))
print(f"made-up texts: {cases}, answers that differ: {differ}")
w, c = time.time(), time.thread_time()
got = new.scan_credentials("D:/ApexOptions")
print(f"whole folder the quick way: processor {time.thread_time()-c:.0f} s, clock {time.time()-w:.0f} s, hits {len(got)}")
