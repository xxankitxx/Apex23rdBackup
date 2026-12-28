"""Print chosen rows of the tick list in full.  py -3.13 show.py 5 13 17"""
import csv, sys
sys.stdout.reconfigure(encoding="utf-8")
want = [int(x) for x in sys.argv[1:]]
for r in csv.DictReader(open("D:/ApexOptions/research/ui30/check/sceptic_lists/orig/doc194_checks.csv", encoding="utf-8-sig")):
    if int(r["no"]) in want:
        print(f"#{r['no']} [{r['section']} | {r['kind']} | agent {r['agent']} | files {r['files']}] checked14={r['checked_by_14']}")
        for k in ("statement", "verdict", "handling", "who_builds_it", "how_proved"):
            print("   ", k.upper() + ":", r[k])
