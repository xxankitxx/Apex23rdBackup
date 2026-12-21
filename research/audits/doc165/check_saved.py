"""Read saved trade, depth-at-fill and forecast records only. No engine imports or writes."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[3]
AUDITS = ROOT / "research" / "audits"
RESULTS = AUDITS / "doc150" / "results"
PACK = AUDITS / "doc162" / "evidence"


def rows(name, directory=RESULTS):
    with (directory / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    live = defaultdict(list)
    for x in rows("paper_21dec", PACK):
        live[x["account"]].append(x)
    identities = set()
    for name, group in live.items():
        identities.add(tuple((t["contract"], t["start"], t["end"], t["paper_qty"],
                              t["paper_buy"], t["paper_sell"]) for t in group))
        print(name, len(group), "gross / static depth net",
              *(round(sum(Decimal(t[k]) for t in group), 2) for k in ("gross", "depth_net")))
    assert len(live) == 4 and len(identities) == 1
    print("trigger records", Counter((t["status"], t["action"]) for t in rows("triggers_21dec", PACK)))
    base = [t for t in rows("trades") if t["account"] == "conductor" and t["status"] == "scored"]
    print("saved baseline trades", len(base))
    for name in ("qty", "touch_qty"):
        units = [int(t[name]) for t in base if t["day"] >= "2026-11-02"]
        extra = [(q+1754)//1755 - (q+3509)//3510 for q in units]
        print(name, "affected trades / fixed-quantity extra cost", sum(x > 0 for x in extra),
              sum(extra)*2*Decimal("23.60"))
    differences = [Decimal(x["trial_plan_pressure_touch"]) - Decimal(x["conductor_touch"])
                   for x in rows("daily_150", PACK)]
    print("better / worse / tied", *(sum((int(d>0)-int(d<0)) == s for d in differences) for s in (1,-1,0)))
    print("archived quote difference / excluding two largest", sum(differences), sum(sorted(differences)[:-2]))
    controls = rows("baseline_check")
    print("voter differs / control differs / standalone checked",
          sum(t["p05_identical"] == "False" for t in controls),
          sum(t["identical"] == "False" for t in controls),
          sum(bool(t["standalone_matches"]) for t in controls))
    # These are already saved order-book photographs, never raw quote tapes.
    fills = {}
    for run in rows("runs"):
        if run["status"] != "scored":
            continue
        file = ROOT / "data/replay/batch/doc150" / run["run_dir"] / "depth.jsonl"
        with file.open(encoding="utf-8") as stream:
            for line in stream:
                event = json.loads(line)
                key = (event["book"], float(event["tin"]), event["kind"])
                assert key not in fills
                fills[key] = event
    for kind, price in (("buy","entry"), ("sell","exit")):
        outside = 0
        for trade in base:
            fill = fills["conductor",float(trade["tin"]),kind]
            outside += not fill["bid"] <= float(trade[price]) <= fill["ask"]
        print(kind, "LTP outside quoted spread", outside)
    for trade in rows("trades"):
        if trade["account"] != "trial_plan_pressure" or trade["status"] != "scored" or not trade["pressure_delay"]:
            continue
        fill = fills[trade["account"],float(trade["tin"]),"sell"]
        age = fill["depth_ns"]/1e9 - float(trade["tout"]) + float(trade["pressure_delay"])
        left, shortfall = int(trade["qty"]), 0.
        for price, size in fill["levels"]:
            used = min(left, size)
            shortfall += used * (fill["bid"]-price)
            left -= used
        print("Pressure", trade["day"], "depth after signal / gross price difference",
              round(age,3), round(shortfall,2) if not left else "incomplete")
    paired = [t for t in rows("probability_marks", PACK) if t["old"]]
    for method in ("p","old"):
        groups, bins = defaultdict(list), defaultdict(list)
        for t in paired:
            estimate = float(t[method])
            error = estimate - float(t["y"])
            groups[t["id"]].append(error**2)
            if t["sec"] == "60":
                bins[min(9,int(10*estimate))].append(error)
        print(method, "paired trade / mark / 60s Brier / ten-bin reliability",
              mean(map(mean,groups.values())), mean(v for a in groups.values() for v in a),
              mean(v*v for a in bins.values() for v in a),
              sum(len(a)*mean(a)**2 for a in bins.values()) / sum(map(len,bins.values())))


if __name__ == "__main__":
    main()
