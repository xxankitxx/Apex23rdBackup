"""Audit 213 / books: are apex/engine/council/c20_8x.py and fade.py the same books as at git HEAD?
1. Whole-module syntax trees are compared after taking out the two changed functions.
2. The two changed functions (HEAD text and today's text) are run on every day of day_levels.json and on odd inputs.
Reads only. Writes nothing."""
import ast, json, os, sys
ROOT = r"D:\ApexOptions"; HERE = os.path.dirname(os.path.abspath(__file__))
priv = os.path.join(HERE, "tmp", "doc210", "books_same")
os.environ.update(APEX_DATA=priv, APEX_RESEARCH=os.path.join(priv, "research"), APEX_PORT="9482", APEX_FAST="1")
sys.path.insert(0, ROOT)
def tree_without(src, fn):
    t = ast.parse(src); out = None
    for i, n in enumerate(t.body):
        if isinstance(n, ast.FunctionDef) and n.name == fn: out = t.body.pop(i); break
    return ast.dump(t), out
ok = True
for mod, fn in (("c20_8x", "_prior"), ("fade", "day_sigma")):
    now = open(os.path.join(ROOT, "apex", "engine", "council", mod + ".py"), encoding="utf-8").read()
    old = open(os.path.join(HERE, f"head_{mod}.py"), encoding="utf-8").read()
    a, fa = tree_without(now, fn); b, fb = tree_without(old, fn)
    same_rest = a == b; ok &= same_rest
    print(f"{mod}.py: everything except {fn}() identical to HEAD: {same_rest}")
    import importlib
    m = importlib.import_module(f"apex.engine.council.{mod}")
    ns_old = dict(vars(m)); exec(compile(ast.Module([fb], []), f"head_{mod}", "exec"), ns_old)
    f_now, f_old = getattr(m, fn), ns_old[fn]
    path = importlib.import_module("apex.engine.council.c20_8x").LEVELS_PATH
    days = sorted(json.load(open(path, encoding="utf-8")))
    probe = days + ["2026-12-28", "2026-12-29", "0000-00-00", "9999-99-99", ""]
    diff = [d for d in probe if f_now(d) != f_old(d)]
    print(f"  {fn}(): {len(probe)} days tried from {os.path.basename(path)} ({days[0]}..{days[-1]}), different answers: {len(diff)}")
    print(f"  {fn}('2026-12-28') today = {f_now('2026-12-28')}")
    ok &= not diff
    if mod == "fade":   # a missing or broken file must still give None in both
        for bad in (os.path.join(HERE, "no_such_file.json"), __file__):
            r1, r2 = f_now("2026-12-28", bad), f_old("2026-12-28", bad); ok &= r1 is None and r2 is None
            print(f"  day_sigma with unreadable file {os.path.basename(bad)}: now {r1}, HEAD {r2}")
print("SAME BOOKS" if ok else "DIFFERENT")
