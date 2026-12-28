"""launcher_v: installed distributions of the running interpreter, first on sys.path wins. Read-only, no pip."""
import importlib.metadata as md, json, sys
rows = {}
for d in md.distributions():
    name = (d.metadata["Name"] or "").lower().replace("_", "-").replace(".", "-")
    rows.setdefault(name, d.version)
json.dump({"exe": sys.executable, "prefix": sys.prefix, "base": sys.base_prefix, "ver": sys.version.split()[0], "d": rows},
          open(sys.argv[1], "w", encoding="utf-8"), indent=0)
print(sys.executable, sys.version.split()[0], len(rows))
