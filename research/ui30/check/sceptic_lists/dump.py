"""Prints panels_all.csv in a short readable form. Reads only."""
import csv, sys
sys.stdout.reconfigure(encoding="utf-8")
a, b = int(sys.argv[1]), int(sys.argv[2])
src = sys.argv[3] if len(sys.argv) > 3 else "../panels_all.csv"
for x in csv.DictReader(open(src, encoding="utf-8-sig")):
    n = int(x["no"])
    if not a <= n <= b: continue
    print(f'#{n} [{x["place"]}] {x["selector"]} :: {x["name"]}')
    print(f'   Q: {x["question"]} | when {x["when_useful"]} | marks {x["useful"]}{x["clear"]}{x["true"]}{x["alive"]} by {x["judged_by"]} | verdict: {x["judge_verdict"]} | words: {x["words_proposed"]}')
    print(f'   BUILD: {x["build_md"]} | {x["builder"]} | {x["outcome"]} | vs: {x["judge_vs_page"]} | owner: {x["owner_asked"]}')
    print(f'   CHECK: {x["check_on_finished_page"]}')
    print(f'   NOTE: {x["conflict_or_note"]} | static {x["static_check"]} | seen: {x["seen_on_a_picture"]}')
