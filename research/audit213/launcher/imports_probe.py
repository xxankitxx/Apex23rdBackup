"""Audit 213 (launcher): every third-party module named in an import statement anywhere under apex/, run_apex.py and
research/audits/doc210 (the code a live start can reach), and whether this interpreter can find it. Nothing is imported."""
import ast, importlib.util, json, os, sys
ROOT = r"D:\ApexOptions"
names = {}
files = [os.path.join(ROOT, "run_apex.py")]
for base in ("apex", os.path.join("research", "audits", "doc210")):
    for dp, dn, fn in os.walk(os.path.join(ROOT, base)):
        dn[:] = [d for d in dn if d != "__pycache__"]
        files += [os.path.join(dp, f) for f in fn if f.endswith(".py")]
bad = []
for p in files:
    try:
        tree = ast.parse(open(p, encoding="utf-8-sig").read())
    except Exception as e:
        bad.append((os.path.relpath(p, ROOT), type(e).__name__)); continue
    for node in ast.walk(tree):
        mods = []
        if isinstance(node, ast.Import):
            mods = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            mods = [node.module]
        for m in mods:
            names.setdefault(m.split(".")[0], set()).add(os.path.relpath(p, ROOT).replace(os.sep, "/"))
local = {"apex", "research", "run_apex", "tests"}
third = sorted(n for n in names if n not in sys.stdlib_module_names and n not in local)
sys.path.insert(0, ROOT)
out = {}
for n in third:
    try:
        ok = importlib.util.find_spec(n) is not None
    except Exception as e:
        ok = False
    out[n] = [ok, sorted(names[n])[:4], len(names[n])]
print(sys.executable)
print("files parsed", len(files), "unparsable", bad)
print("third-party names:", len(third))
for n, (ok, where, k) in out.items():
    print(f"  {'found  ' if ok else 'MISSING'} {n:22s} used in {k:3d} file(s), e.g. {where[0]}")
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), sys.argv[1]), "w"), indent=0)
