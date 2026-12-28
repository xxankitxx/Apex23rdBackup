import json, os, re, sys, time
s = json.load(open("pkgs_system.json", encoding="utf-8")); v = json.load(open("pkgs_venv.json", encoding="utf-8"))
S, V = s["dists"], v["dists"]
print("system:", s["executable"], "usersite on:", s["enable_user_site"], s["usersite"])
print("venv  :", v["executable"], "usersite on:", v["enable_user_site"])
print("\nIn .venv, version differs from system 3.13 (name: venv / system):")
for k in sorted(V):
    if k in S and S[k][0] != V[k][0]:
        print(f"  {k}: {V[k][0]} / {S[k][0]}")
print("\nIn .venv but NOT in system 3.13:")
for k in sorted(V):
    if k not in S:
        print(f"  {k} {V[k][0]}")
print("\nSame version in both:", sum(1 for k in V if k in S and S[k][0] == V[k][0]), "of", len(V))
req = [re.split(r"[<>=\[ ]", l.strip())[0].lower().replace("_", "-") for l in open(r"D:\ApexOptions\requirements.txt", encoding="utf-8") if l.strip() and not l.startswith("#")]
print("\nrequirements.txt names missing from system 3.13:", [r for r in req if r not in S])
print("requirements.txt names missing from .venv:", [r for r in req if r not in V])
pins = {}
for l in open(r"D:\ApexOptions\requirements-win313.txt", encoding="utf-8"):
    l = l.strip()
    if l and not l.startswith("#") and "==" in l:
        n, ver = l.split("==")
        pins[n.lower().replace("_", "-")] = ver
print("pins:", len(pins), "| .venv off its pin:", [(k, V.get(k, ["absent"])[0], p) for k, p in pins.items() if V.get(k, [None])[0] != p])
print("system 3.13 vs the pins (name: system / pin):")
for k, p in sorted(pins.items()):
    if S.get(k, ["absent"])[0] != p:
        print(f"  {k}: {S.get(k, ['absent'])[0]} / {p}")
print("\nsystem dist locations:", sorted({x[1] for x in S.values()}))
