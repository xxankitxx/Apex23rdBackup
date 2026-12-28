"""Audit 213 (launcher): list installed distributions of the running interpreter. Read-only, no pip."""
import importlib.metadata as md, json, os, sys, site
rows = {}
for d in md.distributions():
    name = (d.metadata["Name"] or "").lower().replace("_", "-")
    try:
        loc = str(d.locate_file(""))
    except Exception:
        loc = "?"
    rows[name] = [d.version, loc]
out = {"executable": sys.executable, "base": sys.base_prefix, "prefix": sys.prefix, "version": sys.version,
       "path": sys.path, "usersite": site.getusersitepackages(), "enable_user_site": site.ENABLE_USER_SITE, "dists": rows}
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), indent=1)
print(sys.executable, sys.version.split()[0], len(rows), "distributions")
