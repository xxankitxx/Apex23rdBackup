# who still reads or fills the 17 blocks the panel list says could go
import pathlib, re
ids = ["chip-cv", "netForecast", "netDecision", "hudratchetmap", "insHeadline", "insRequirements", "insReadout", "insMethod", "hw2",
       "labnext", "fcgrid", "fcsay", "fcfoot", "qpo", "qflow", "qstate", "qgreeks", "lstat", "sprt", "posCall", "insCall", "oldring",
       "hudgauge", "hudtug", "huddist", "hud-fold", "hud-live-status", "cmtstate", "cmtvcard", "cmtgrade", "episode", "advisors", "tri"]
root = pathlib.Path("D:/ApexOptions")
files = [p for p in (root/"apex"/"static").iterdir() if p.suffix in (".js", ".html", ".css")]
files += [p for p in (root/"tests").iterdir() if p.suffix in (".py", ".cjs", ".mjs")]
files += [root/"apex"/"preview_server.py", root/"apex"/"session_evidence.cjs", root/"research"/"ui30"/"check"/"oracle.mjs"]
txt = {}
for p in files:
    try: txt[p] = p.read_text(encoding="utf-8", errors="replace")
    except OSError: pass
for i in ids:
    out = []
    for p, t in txt.items():
        n = len(re.findall(r"(?<![\w-])" + re.escape(i) + r"(?![\w-])", t))
        if n: out.append(f"{p.name}:{n}")
    print(i, "->", ", ".join(out))
