"""Which test files touch a file changed on 25 Dec. Read only."""
import re, pathlib, json
R = pathlib.Path(__file__).resolve().parents[4]
py = "book_names breadth_live dashboard_anchors preview_server session_evidence run_apex config conductor voice pred commentary decision_commentary cmt_pair cmt_basket track scorecard leaders stat tradecard".split()
static = [p.name for p in (R / "apex/static").iterdir() if p.is_file()]
out = {}
for p in sorted((R / "tests").rglob("*")):
    if p.suffix not in (".py", ".cjs", ".js", ".mjs") or "__pycache__" in str(p): continue
    t = p.read_text("utf-8", errors="replace"); hit = set()
    for s in static:
        if re.search(r"(?<![\w-])" + re.escape(s) + r"(?!\w)", t): hit.add(s)
    for m in py:
        pat = {"config": None, "run_apex": r"run_apex", "session_evidence": r"session_evidence|Recorder\b|evidence_recorder"}.get(m, rf"\b{m}\b")
        if pat and re.search(r"(from|import)[^\n]*" + pat + r"|apex[./\\]+[\w./\\]*" + pat, t): hit.add(m + ".py" if m != "session_evidence" else "session_evidence.cjs")
    if re.search(r"engine_main|Rig\(", t): hit.add("(engine)")
    if "STATIC" in t or "static" in t and not hit: hit.add("(static)")
    if hit: out[p.relative_to(R).as_posix()] = sorted(hit)
json.dump(out, open(R / "research/ui30/break/K6/tests_touching.json", "w"), indent=0)
print(len(out), "of", len([p for p in (R / 'tests').rglob('*') if p.suffix in ('.py', '.cjs', '.js') and '__pycache__' not in str(p)]))
print("py:", sum(k.endswith(".py") for k in out), "node:", sum(not k.endswith(".py") for k in out))
