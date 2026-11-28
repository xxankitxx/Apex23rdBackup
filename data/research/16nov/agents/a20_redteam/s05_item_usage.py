"""s05: which photograph items is the team actually using? Counts every w_<item> / w["item"] / w.get("item") in the
other agents' scripts (read-only), plus the items the brief names. Writes item_usage.csv (the 'most-used' list)."""
import os, re, sys, glob
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd

AG = r"D:\ApexOptions\data\research\16nov\agents"
df = lab.trades()
items = {c[2:] for c in df.columns if c.startswith("w_")}
pat = [re.compile(r"\bw_([a-z0-9_]+)"), re.compile(r"w\[\s*[\"']([a-z0-9_]+)[\"']\s*\]"), re.compile(r"w\.get\(\s*[\"']([a-z0-9_]+)[\"']"),
       re.compile(r"[\"']([a-z0-9_]+)[\"']")]
use, files = {}, {}
nfiles = 0
for path in glob.glob(os.path.join(AG, "*", "*.py")) + glob.glob(os.path.join(AG, "*", "*.md")):
    ag = os.path.basename(os.path.dirname(path))
    if ag == "a20_redteam":
        continue
    try:
        txt = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        continue
    nfiles += 1
    seen = set()
    for i, p in enumerate(pat):
        for m in p.finditer(txt):
            k = m.group(1)
            if k in items:
                if i < 3:
                    use[k] = use.get(k, 0) + 1
                seen.add(k)
    for k in seen:
        files.setdefault(k, set()).add(ag)
brief = open(r"D:\ApexOptions\data\research\16nov\README.md", encoding="utf-8").read()
named = set()
for m in re.finditer(r"w_([a-z0-9_]+)", brief):
    if m.group(1) in items:
        named.add(m.group(1))
for m in re.finditer(r"`w_mv5 \.\. w_mv300`", brief):
    named |= {"mv5", "mv10", "mv30", "mv60", "mv120", "mv300"}
for k in ("oi_net_help5", "oi_net_help15", "oi_net_help30"):
    named.add(k)
rows = [{"item": k, "agents": len(files.get(k, ())), "mentions": use.get(k, 0), "in_brief": k in named} for k in items]
U = pd.DataFrame(rows)
U["score"] = U.agents * 10 + U.mentions.clip(upper=50) / 5 + U.in_brief * 15
U = U.sort_values(["score", "item"], ascending=[False, True]).reset_index(drop=True)
U.to_csv("item_usage.csv", index=False)
print("agent files read", nfiles, " items named in the brief", len(named), " items used by at least one agent", int((U.agents > 0).sum()))
print(U.head(80).to_string())
