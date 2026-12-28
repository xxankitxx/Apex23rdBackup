"""Counts for the report, from panels_all.csv. Reads only."""
import collections, csv, pathlib
rows = list(csv.DictReader(open(pathlib.Path(__file__).parent.parent / "panels_all.csv", encoding="utf-8-sig")))
C = collections.Counter
who = lambda r: "judges" if r["judged_by"].startswith("judge") else "me, old page" if "no judge" in r["judged_by"] else "me, new"
print("rows", len(rows), C(who(r) for r in rows))
old = [r for r in rows if r["outcome"] != "ADDED"]
print("old blocks", len(old), C(r["outcome"] for r in old)); print("new blocks", C(r["outcome"] for r in rows if r["outcome"] == "ADDED"))
for w in ("judges", "me, old page"): print(" ", w, C(r["outcome"] for r in old if who(r) == w))
def verdict(v):
    v = v.upper()
    return "KEEP AND SHRINK" if v.startswith("KEEP AND SHRINK") else "KEEP" if v.startswith("KEEP") else "MERGE" if v.startswith(("MERGE", "MOVE")) else "FOLD LOW" if v.startswith("FOLD") else "REMOVE FROM SIGHT" if v.startswith("REMOVE") else "ADD" if v.startswith("ADD") else v
print("judges' verdicts", C(verdict(r["judge_verdict"]) for r in rows if who(r) == "judges")); print("my verdicts, old page", C(verdict(r["judge_verdict"]) for r in rows if who(r) == "me, old page"))
print("by place", C(r["place"] for r in rows))
sight = [r for r in rows if r["place"][0] == "S"]
print("in sight", len(sight), "old", sum(r["outcome"] != "ADDED" for r in sight), "| behind a closed fold only", sum(r["place"][0] == "F" and r["outcome"] != "OUT OF SIGHT" for r in rows))
print("page against judge", C(r["judge_vs_page"] for r in rows if r["judge_vs_page"]))
nn = [r for r in rows if r["build_md"].startswith("not named")]
print("BUILD.md does not name", len(nn), "of which in sight", [r["selector"] for r in nn if r["place"][0] == "S"])
ow = [r for r in rows if r["owner_asked"] and not r["owner_asked"].startswith("council")]
print("owner asked", len(ow), C(r["outcome"] for r in ow))
print("rows without a check", sum(not r["check_on_finished_page"] for r in rows), "| rows with a note", sum(bool(r["conflict_or_note"]) for r in rows))
print("builders", C(b for r in rows for b in r["builder"].split("+")))
