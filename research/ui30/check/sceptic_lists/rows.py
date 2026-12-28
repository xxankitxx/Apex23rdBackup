"""rows.py A B : tick rows A..B, compact."""
import csv, sys, os
here = os.path.dirname(os.path.abspath(__file__)); a, b = int(sys.argv[1]), int(sys.argv[2])
for r in csv.DictReader(open(os.path.join(here, "orig", "doc194_checks.csv"), encoding="utf-8-sig")):
    if a <= int(r["no"]) <= b:
        print(f'#{r["no"]} [{r["section"]}|{r["kind"]}|{r["agent"]}] {r["statement"]}\n   V: {r["verdict"]}\n   H: {r["handling"]} | {r["who_builds_it"]}\n   P: {r["how_proved"]}')
