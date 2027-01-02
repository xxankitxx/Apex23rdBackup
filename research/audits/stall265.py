"""Rebuild the Doc 264 pressure and isolation I/O tails from saved clocks only."""
import argparse
import json
from datetime import datetime, timedelta
from math import ceil
from pathlib import Path
from statistics import median

DOCS = Path(__file__).resolve().parents[2] / "docs"
OLD = DOCS / "evidence264"
OUT = DOCS / "evidence265" / "old-io.json"
SIDES = ("before", "after")


def read(name):
    return json.loads((OLD / (name + ".json")).read_bytes())


def distribution(rows):
    out = {"callbacks": len(rows)}
    for stage in ("write", "swap"):
        v = sorted(r[stage] for r in rows if r[stage] is not None)
        out[stage] = dict(n=len(v), median=round(median(v), 5),
                          p99=v[ceil(.99 * len(v)) - 1], max=v[-1],
                          over50=sum(x > 50 for x in v), over100=sum(x > 100 for x in v),
                          over1000=sum(x > 1000 for x in v))
    return out


def host_summary(host, start, end, interior=False):
    """Select entire sample bins. Never prorate a CPU delta or sum rates."""
    ix = [i for i, x in enumerate(host) if
          (x["start"] >= start and x["end"] <= end if interior else
           x["start"] < end and x["end"] > start)]
    bins = [host[i] for i in ix]
    result = dict(first=ix[0], last=ix[-1], count=len(bins),
                  spanMs=round(bins[-1]["end"] - bins[0]["start"], 3),
                  panelCpuMs=sum(x["monitor_cpu_ms"] for x in bins),
                  zeroTransferBins=sum(x["disk_transfers_s"] == 0 for x in bins))
    for key in ("actual_mhz", "busy_pct", "queue", "disk_ms", "disk_transfers_s", "pages_input_s"):
        values = [x[key] for x in bins]
        result[key] = [min(values), round(median(values), 5), max(values)]
    return result


def timeline(run, host, i, side):
    rows = run["rows"]
    r = rows[i][side]
    assert run["spec"] == "150@1@1r" and rows[i]["first"] != side
    following = rows[i + 1]
    next_at = following[following["first"]]["at"]
    # pressure264 stamps 'at' before the fixed probe and CPU read. Only durations
    # survived for later stages. Include an allowance for rounded stamps and spans.
    start = r["at"] + r["pre"] / 1000
    end = next_at - r["post"] / 1000
    prior = sum(r[k] for k in ("parse", "files", "calc", "sample", "row", "pack", "serialize"))
    early = start + prior - .005
    late = end - r["swap"] - r["write"] + .005
    assert early <= late < early + r["write"]
    neighbors = []
    for row in rows[i - 1:i + 2]:
        for arm in sorted(SIDES, key=lambda s: s != row["first"]):
            a = row[arm]
            neighbors.append(dict(i=row["i"], side=arm, at=a["at"], elapsed=a["elapsed"],
                                  write=a["write"], swap=a["swap"], cpu=a["cpu"], gc=a["gc"]))
    # observer187 base + rich258 offset + latency258 begin + publication index.
    event = datetime.fromisoformat("2027-01-05T10:00:00+05:30") + timedelta(seconds=i - 2120)
    return dict(i=i, side=side, generated=event.isoformat(), sequence=2 * (i + 1),
                secondsSinceSale=i - 130, raw=r, neighbors=neighbors,
                writeStartRangeMs=[round(early, 4), round(late, 4)],
                writeEndRangeMs=[round(early + r["write"], 4), round(late + r["write"], 4)],
                touchingCallback=host_summary(host, start, start + r["elapsed"]),
                insideWrite=host_summary(host, late, early + r["write"], True))


def survey(harness, expected):
    names = [w["name"] for w in read("workloads") if f"tests/{harness}264.cjs" in w["command"]]
    totals, tails = {}, []
    for side in SIDES:
        all_rows, warm = [], []
        for name in names:
            for j, run in enumerate(read(name)["runs"], 1):
                shared = harness == "pressure"
                rows = run["rows"] if shared else run[side]["rows"]
                assert len(rows) == 232 * run["hz"]
                for i, row in enumerate(rows):
                    assert i == row["i"]
                    r = row[side] if shared else row
                    assert (r["write"] is None) == (r["swap"] is None)
                    all_rows.append(r)
                    if i >= 10 * run["hz"]:
                        warm.append(r)
                    if max(r["write"] or 0, r["swap"] or 0) > 50:
                        other = "after" if side == "before" else "before"
                        peer = row[other] if shared else run[other]["rows"][i]
                        tails.append(dict(name=name, trial=j, spec=run["spec"], i=i, side=side,
                                          first=row.get("first"), warm=i >= 10 * run["hz"],
                                          at=r["at"], write=r["write"], swap=r["swap"],
                                          elapsed=r["elapsed"], cpu=r["cpu"], gc=r["gc"],
                                          peerMs=peer["elapsed"], peerWrite=peer["write"],
                                          peerSwap=peer["swap"]))
        assert (len(all_rows), len(warm)) == expected
        totals[side] = dict(all=distribution(all_rows), warm=distribution(warm))
    return dict(**totals, eitherStageOver50=sorted(tails, key=lambda r: -max(r["write"], r["swap"])))


def report():
    pressure = survey("pressure", (15312, 14652))
    isolated = survey("isolate", (5104, 4884))
    stalls = [x for x in pressure["eitherStageOver50"] if x["write"] > 1000]
    assert [(x["name"], x["trial"], x["i"], x["side"]) for x in stalls] == [
        ("swap", 1, 196, "before"), ("swap", 1, 205, "after")]
    run = read("swap")["runs"][0]
    capture = read("host-swap")
    host = capture["rows"]
    assert capture["status"] == 0 and all(a["end"] == b["start"] for a, b in zip(host, host[1:]))
    jobs = read("timing")
    assert jobs["python"]["started"] <= jobs["swap"]["started"] < jobs["swap"]["ended"] <= jobs["python"]["ended"]
    events = [timeline(run, host, x["i"], x["side"]) for x in stalls]
    assert [e["insideWrite"]["count"] for e in events] == [15, 10]
    return dict(
        scope="Doc 264 generated pressure and isolated callbacks. Before is Doc 263. After is Doc 264.",
        units="Milliseconds except pre/post in microseconds. at is monotonic. Generated dates are unpaced.",
        sampling="Stage statistics omit nulls. Warm starts at 10 logical seconds. p99 uses nearest rank.",
        stages="write covers a no-op cancelSwap and writeFileSync. swap includes placement and commit. "
               "Timers were absent. Neither the open/data/close split nor immediate rename attempts were logged.",
        host="Zero-based host-swap indices inclusive. Arrays are min, median, max of full bins. "
             "disk_ms is system mean time per transfer. queue is processor queue length. Panel CPU is process time. "
             "touchingCallback uses at + pre/1000 and elapsed, including entire edge bins. "
             "insideWrite uses only bins within conservative write bounds from the prior stages and next stamp. "
             "Host and thread counters cannot identify individual file operations or establish causality.",
        swapWithinPythonWindow=True,
        stampSeparationMs=round(events[1]["raw"]["at"] - events[0]["raw"]["at"], 3),
        swapTrial1=events, pressure=pressure, isolated=isolated)


def main(save=False):
    result = report()
    if save:
        OUT.write_bytes((json.dumps(result, indent=2) + "\n").encode())
    if json.loads(OUT.read_bytes()) != result:
        raise ValueError("Doc 264 I/O reconstruction differs from the saved report")
    for event in result["swapTrial1"]:
        print(event["side"], event["i"], event["raw"]["write"], event["insideWrite"]["count"], "host bins")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", action="store_true")
    main(parser.parse_args().save)
