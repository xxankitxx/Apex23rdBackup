import sys, time
sys.argv = ["x"]
src = open(r"D:\ApexOptions\data\research\14nov\agents\_verify\squeeze\verify_xfade.py", encoding="utf-8").read()
src = src.split("R = arena.evaluate(")[0]
src = src.replace('LOG = open(os.path.join(OUT, "verify.log"), "a", encoding="utf-8")', 'LOG = open(os.path.join(OUT, "smoke.log"), "w", encoding="utf-8")')
exec(compile(src, "verify_head", "exec"))
days = [d for d in arena.sessions("found") if not arena.is_expiry(d)][:2]
for d in days:
    t = time.time(); ctx = arena.context(d); t1 = time.time()
    s = wrapped(ctx); t2 = time.time()
    print(d, "ctx", round(t1-t,1), "wrapped", round(t2-t1,1), "sig", len(s), "nday", NDAY.get(d))
print(len(BASE), {k: len(v) for k, v in VAR.items()})
import pandas as pd
print(pd.DataFrame(BASE)[["day","i_in","i_out","side","ret","why","tag"]].head(12).to_string())
print(pd.DataFrame(VAR["nu11"])[["day","i_sig","i_in","i_out","side","ret","why"]].to_string())
print(pd.DataFrame(VAR["nt11"])[["day","i_sig","i_in","i_out","side","ret","why"]].to_string())
