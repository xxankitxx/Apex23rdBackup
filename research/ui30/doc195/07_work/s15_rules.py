"""Can any book, live or test, decide on the option levels? Read the shipped configuration and every rule on file."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import sys, tempfile, json, re, io, tokenize
os.environ["APEX_DATA"] = tempfile.mkdtemp(prefix="ag07_"); os.environ["APEX_PORT"] = "8907"; sys.dont_write_bytecode = True
sys.path.insert(0, "D:/ApexOptions")
from apex import config
from apex.engine import rules, conductor, feature_quality
SL = {"sl_room_up_pct", "sl_room_dn_pct", "sl_n_res", "sl_n_sup", "sl_next_res"}
def factors(r):
    out = {r.get("factor")} if r.get("factor") else set()
    for c in r.get("allow_all") or (): out.add(c.get("factor"))
    for g in r.get("block_any") or ():
        for c in g: out.add(c.get("factor"))
    return {str(f).split("=")[0] for f in out if f}
reg = rules.register_rules()
print("books in config.VARIANTS:", len(config.VARIANTS), "| rules in the register:", len(reg), "| coded rules:", len(rules.CODED))
used = {n: p.get("rules") for n, p in config.VARIANTS.items() if p.get("rules")}
print("books that carry rules:", len(used), "| rule ids they use:", sorted({r for v in used.values() for r in v}))
allf = set().union(*[factors(r) for r in reg.values()])
print("readings used by all register rules:", len(allf), "| level readings among them:", sorted(allf & SL))
pool = json.load(open("D:/ApexOptions/apex/rules/pool.json", encoding="utf-8"))
print("rules named in the pool file:", sorted({e.get("rule") for e in pool.get("entries", []) if e.get("rule")} | {g.get("rule") for g in pool.get("guards", []) if g.get("rule")}))
print("the five readings are on the blocked list:", SL <= set(feature_quality.policy()["blocked"]), "| blocked in all:", len(feature_quality.policy()["blocked"]))
print("a new rule on one of them would be refused:", feature_quality.problems({"id": "R-999", "factor": "sl_room_up_pct", "op": ">=", "line": 2}))
print("grandfathered rules:", list(feature_quality.policy().get("grandfathered", {})))
gf = [g for g in feature_quality.policy().get("grandfathered", {}) if factors(reg.get(g, {})) & SL]; print("  of them on a level reading:", gf)
# parameters of any book that name the levels
hit = [(n, k) for n, p in config.VARIANTS.items() for k, v in p.items() if re.search(r"sr_in|sr_breaks|strike_lv|sl_room|sl_n_|sl_next", f"{k} {v}")]
print("book parameters naming the levels:", hit)
# which readings come AFTER the levels in the same block, so an error in view() would lose them
src = open("D:/ApexOptions/apex/engine/weather.py", encoding="utf-8").read(); a = src.index('sl = ctx.get("strike_lv")'); b = src.index("def _photo_v3")
later = set(re.findall(r'out\["(\w+)"\]', src[a:b])) - SL
print("readings built after the levels in the same block:", len(later), "| used by register rules:", sorted(allf & later))
