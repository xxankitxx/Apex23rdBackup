"""generic resumable runner: py batch.py <store.json> <maker.py>; maker defines SPECS = [(group, side, conds) or ('any', [specs...])]."""
from core import *
import importlib.util
store, maker = sys_argv = __import__("os").environ["B_STORE"], __import__("os").environ["B_MAKER"]
sp = importlib.util.spec_from_file_location("mk_", os.path.join(HERE, maker)); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
OUT = os.path.join(HERE, store); done = json.load(open(OUT)) if os.path.exists(OUT) else {}
def build(s):
    if s[0] == "any": return any_of(*[mk(*x) for x in s[1]]), " | ".join(name(*x) for x in s[1])
    return mk(*s), name(*s)
t0 = time.time(); n = 0; left = 0
for s in M.SPECS:
    rule, nm = build(s)
    if nm in done: continue
    if time.time() - t0 > float(os.environ.get("B_SECS", "50")): left += 1; continue
    rec, *_ = full(rule, nm, two=False); rec["spec"] = s; done[nm] = rec; n += 1
json.dump(done, open(OUT, "w"), indent=0); print("ran", n, "total", len(done), "left", left)
