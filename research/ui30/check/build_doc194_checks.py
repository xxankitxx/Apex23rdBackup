"""Makes doc194_checks.csv: the 176 findings of document 194 with a verdict, what is done about each, who builds it and
how it will be proved. The words stand in doc194_checks_src.txt, one block a finding; this file only joins and checks.
Rows 177 on: sentences of the document the list of 176 left out; their statements stand in doc194_more_findings.csv.
Run:  py -3.13 research/ui30/check/build_doc194_checks.py"""
import csv, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
SRC, OUT = HERE / "doc194_checks_src.txt", HERE / "doc194_checks.csv"
FIND = HERE.parent / "doc194/14_work/findings.csv"
MORE = HERE / "doc194_more_findings.csv"
KIND = {
    "FIX": "fix now",
    "SWITCH": "behind a switch, waiting for the owner",
    "OWNER": "waiting for the owner, not built",
    "NOT": "not done because it contradicts an owner decision",
    "ANSWERED": "research already answered",
    "RECORD": "record only",
    "HOLE": "HOLE: fix now, but nobody builds it",
}
VERDICTS = ("TRUE", "PARTLY", "FALSE", "NOT SETTLED")

def rows():
    seen = {}
    for n, line in enumerate(SRC.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        parts = [x.strip() for x in line.split("|")]
        if len(parts) != 6:
            sys.exit(f"line {n}: {len(parts)} parts, not 6: {line[:80]}")
        no, verdict, handling, why, builder, proof = parts
        if no in seen:
            sys.exit(f"line {n}: finding {no} twice")
        if handling not in KIND:
            sys.exit(f"line {n}: handling {handling}")
        if not verdict.startswith(VERDICTS):
            sys.exit(f"line {n}: verdict {verdict}")
        if not re.search(r"\(\d\d", verdict):
            sys.exit(f"line {n}: no report number in {verdict}")
        if handling == "FIX" and not re.search(r"B[1-6]", builder):
            sys.exit(f"line {n}: fix now without a builder is a HOLE")
        seen[no] = (verdict, KIND[handling] + (": " + why if why else ""), builder, proof)
    return seen

def main():
    src = rows()
    find = [f for p in (FIND, MORE) if p.exists() for f in csv.DictReader(p.open(encoding="utf-8-sig"))]
    missing = [f["no"] for f in find if f["no"] not in src]
    extra = [n for n in src if n not in {f["no"] for f in find}]
    head = ["no", "statement", "section", "kind", "files", "agent", "checked_by_14", "verdict", "handling", "who_builds_it", "how_proved", "outcome"]
    with OUT.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        for x in find:
            v = src.get(x["no"], ("", "", "", ""))
            w.writerow([x[k] for k in head[:7]] + list(v) + [""])
    count = {}
    for v in src.values():
        k = v[1].split(":")[0]
        count[k] = count.get(k, 0) + 1
    print(len(find), "rows;", len(src), "filled; missing", missing or "none", "; unknown", extra or "none")
    for k, n in sorted(count.items(), key=lambda t: -t[1]):
        print(f"{n:4d}  {k}")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
