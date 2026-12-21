"""27 Oct: the study's summit trades (earlier records) beside the replay's. Read-only."""
import os, sys, json, time
ROOT = r"D:\ApexOptions"; DAY = "2026-10-27"; RUN = sys.argv[1]; sys.argv = sys.argv[:1]
os.environ["APEX_SUMMIT_DIR"] = os.path.join(ROOT, "research", "summit16dec", "ranges")
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "best15dec"))
import akit as AK
hm = lambda t: time.strftime("%H:%M:%S", time.gmtime(float(t) + 19800))
row = lambda t: f"{hm(t['t_in'])}-{hm(t['t_out'])} {str(t.get('src') or t.get('book')):11s} {t['rr']} {float(t['strike']):.0f} {float(t['entry']):8.2f} -> {float(t['exit']):8.2f} {100*(float(t['exit'])/float(t['entry'])-1):+6.1f} %  {str(t.get('reason'))[:60]}"
print("akit names:", [n for n in dir(AK) if not n.startswith('_')][:60])
src = AK.BK.books(DAY) if hasattr(AK.BK, "books") else None
print(type(src), list(src)[:5] if src else None)
for b in ("spot_orb45", "apex_edge"):
    print("study", b); [print("   ", row(t)) for t in (src or {}).get(b, {}).get("trades", [])]
J = json.load(open(os.path.join(RUN, "paper", DAY + ".json"), encoding="utf-8"))
for b in ("spot_orb45", "apex_edge"):
    print("replay", b)
    for t in J[b]["trades"]: print("   ", row(t)); print("      ", {k: v for k, v in t.items() if k not in ("t_in","t_out","entry","exit","rr","strike","reason")})
