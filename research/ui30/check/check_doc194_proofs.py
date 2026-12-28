"""Does every proof named in doc194_checks.csv exist? Looks up each file, each quoted case name and each test_ name in the
file it is quoted from. Run it again after any test was renamed:  py -3.13 research/ui30/check/check_doc194_proofs.py"""
import csv, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
PATH = re.compile(r"(?:tests|research|apex|docs|data)/[\w./-]*\w\.(?:cjs|mjs|py|jsonl|json|js|md|csv|pdf|html|css)\b|\b(?:index\.html|folds\.js|insights\.js|panels\.js|truefill\.py|app\.js)")
SHORT = {"index.html": "apex/static/index.html", "folds.js": "apex/static/folds.js", "insights.js": "apex/static/insights.js",
         "panels.js": "apex/static/panels.js", "app.js": "apex/static/app.js", "truefill.py": "apex/engine/truefill.py"}
LATER = ("data/logs/perf_2026-12-28.jsonl",)
PAGE = {"market evidence", "take cheaper", "market", "all-in comparison"}          # words on the page, not case names
norm = lambda s: re.sub(r"\s+", " ", s.replace("\\'", "'").replace("’", "'").replace("“", '"').replace("”", '"').replace("\\", "")).lower()
text = {}

def body(p):
    if p not in text:
        text[p] = norm((ROOT / p).read_text(encoding="utf-8", errors="replace"))
    return text[p]

def main():
    bad = names = files = 0
    for r in csv.DictReader((Path(__file__).with_name("doc194_checks.csv")).open(encoding="utf-8-sig")):
        s, last = r["how_proved"], None
        for m in re.finditer(PATH.pattern + r'|"([^"]{4,})"|\b(test_\w+)', s):
            t = m.group(0)
            if m.group(1) is None and m.group(2) is None:
                p = SHORT.get(t, t)
                if p in LATER:
                    last = None; continue
                files += 1
                if not (ROOT / p).exists():
                    bad += 1; print(f"{r['no']:>4}  no such file: {p}"); last = None
                else:
                    last = p if p.endswith((".cjs", ".py", ".js", ".md", ".html")) else None
                continue
            q = m.group(1) or m.group(2)
            if norm(q) in PAGE or last is None or (m.group(2) and not last.endswith(".py")):
                continue
            if last.startswith("tests/") or "missing_cases" in last:
                names += 1
                if norm(q) not in body(last):
                    bad += 1; print(f"{r['no']:>4}  not in {last}: {q[:110]}")
    print(files, "files and", names, "case names looked up;", bad, "to look at")
    return bad

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(1 if main() else 0)
