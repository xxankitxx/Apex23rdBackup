"""launcher_v: compare the two package lists made by pk.py, and the requirement lines against the system Python."""
import json, re, sys
s = json.load(open("pk_system.json", encoding="utf-8")); v = json.load(open("pk_venv.json", encoding="utf-8"))
sd, vd = s["d"], v["d"]
same = sorted(n for n in vd if sd.get(n) == vd[n])
diff = sorted(n for n in vd if n in sd and sd[n] != vd[n])
only = sorted(n for n in vd if n not in sd)
print("system:", s["exe"], s["ver"], len(sd), "packages")
print("venv  :", v["exe"], v["ver"], len(vd), "packages; prefix", v["prefix"], "base", v["base"])
print("same version in both:", len(same), "of", len(vd))
print("other version:", len(diff)); print("only in venv:", only)
for n in diff:
    print(f"   {n:22s} venv {vd[n]:14s} system {sd[n]}")
def key(x):
    return tuple(int(p) if p.isdigit() else 0 for p in re.split(r"[.+]", x)[:4])
bad = []
for line in open(r"D:\ApexOptions\requirements.txt", encoding="utf-8"):
    line = line.split("#")[0].strip()
    if not line:
        continue
    m = re.match(r"([A-Za-z0-9_.-]+)(\[[^\]]*\])?\s*(.*)", line)
    name = m.group(1).lower().replace("_", "-"); spec = m.group(3)
    for tag, d in (("system", sd), ("venv", vd)):
        have = d.get(name)
        ok = have is not None
        for op, want in re.findall(r"(>=|<)\s*([0-9][0-9.]*)", spec):
            if have is not None:
                ok = ok and (key(have) >= key(want) if op == ">=" else key(have) < key(want))
        if not ok:
            bad.append((tag, line, have))
print("requirement lines not met:", bad)
pins = {}
for line in open(r"D:\ApexOptions\requirements-win313.txt", encoding="utf-8"):
    line = line.split("#")[0].strip()
    if "==" in line:
        n, ver = line.split("==", 1); pins[n.strip().lower().replace("_", "-").replace(".", "-")] = ver.strip()
print("pins:", len(pins), "| venv off its pin:", sorted(n for n in pins if vd.get(n) != pins[n]),
      "| system equal to the pin:", sum(1 for n in pins if sd.get(n) == pins[n]), "of", len(pins))
