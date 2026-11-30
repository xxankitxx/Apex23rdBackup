"""29 Nov (docs/119 section 4a): the account with two refusals switched off, against the account as it is.

Baseline: data/replay/batch/today28_<day> (out/night_report.json).
Variant:  data/replay/batch/vetooff29_<day>, run with APEX_VETO_OFF=vwap,blowoff (out/night_report_vetooff29.json,
          written by `NIGHT_PREFIX=vetooff29 py -3.13 research/first_passage/night_report.py`).

Control: on a day where the baseline refused nothing for those two reasons the two runs take the same path, so the
account's trades must be identical. Any difference there means the comparison is not clean, and it is printed.

    py -3.13 research/first_passage/night_veto_compare.py"""
import json
import os
import statistics

OUT = os.path.join(r"D:\ApexOptions", "research", "first_passage", "out")
OFF = ("extreme adverse vwap dispersion", "ORB blowoff overextension")
NAMES = {"apex_edge": "pullback", "spot_orb45": "ORB"}
KEY = ("time_in", "time_out", "src", "strike", "rr", "entry", "exit", "lots", "pnl_rs")


def sig(t):
    return tuple(t.get(k) for k in KEY)


def main():
    B = json.load(open(os.path.join(OUT, "night_report.json"), encoding="utf-8"))
    V = json.load(open(os.path.join(OUT, "night_report_vetooff29.json"), encoding="utf-8"))
    if B["problems"] or V["problems"]:
        print("STOP: a run has unfinished tapes:", B["problems"], V["problems"])
        return 1
    q = set(B["quarantined"])
    days = sorted(d for d in B["days"] if d not in q)
    if sorted(d for d in V["days"] if d not in q) != days:
        print("STOP: the two runs do not cover the same days")
        return 1
    acc = lambda J, d: J["days"][d]["books"]["conductor"]
    control, treated, broken = [], [], []
    for d in days:
        hit = [e for e in B["days"][d]["blocks"] if any(k in e["why"] for k in OFF)]
        (treated if hit else control).append(d)
        if not hit and [sig(t) for t in acc(B, d)["trades"]] != [sig(t) for t in acc(V, d)["trades"]]:
            broken.append(d)
    print(f"counted days: {len(days)}; control days (neither refusal fired in the baseline): {len(control)}; "
          f"days where one fired: {len(treated)}")
    print(f"CONTROL: account trades identical on {len(control) - len(broken)} of {len(control)} control days"
          + (f"  ** DIFFERENT on {broken} - the comparison is not clean **" if broken else ""))
    still = [(d, e["time"], e["why"]) for d in days for e in V["days"][d]["blocks"] if any(k in e["why"] for k in OFF)]
    print(f"refusals of the two kinds still logged in the variant (must be 0): {len(still)} {still[:3]}")

    def line(label, ds):
        b = [acc(B, d)["day_pct"] for d in ds]
        v = [acc(V, d)["day_pct"] for d in ds]
        tb = [t for d in ds for t in acc(B, d)["trades"]]
        tv = [t for d in ds for t in acc(V, d)["trades"]]
        print(f"{label}: {len(ds)} days")
        for nm, x, t in (("as it is", b, tb), ("two refusals off", v, tv)):
            print(f"    {nm:17s} day % sum {sum(x):+7.1f}, middle {statistics.median(x):+6.1f}, up {sum(p > 0 for p in x)}, "
                  f"down {sum(p < 0 for p in x)}, worst {min(x):+.1f}; trades {len(t)}, won {sum(r['ret_pct'] > 0 for r in t)}, "
                  f"lost {sum(r['ret_pct'] < 0 for r in t)}, <= -8 %: {sum(r['ret_pct'] <= -8 for r in t)}, "
                  f">= +19.5 %: {sum(r['ret_pct'] >= 19.5 for r in t)}")
        print(f"    difference (off minus as it is): {sum(v) - sum(b):+.1f} points; better on "
              f"{sum(y > x for x, y in zip(b, v))} days, worse on {sum(y < x for x, y in zip(b, v))}, same on "
              f"{sum(y == x for x, y in zip(b, v))}")

    print()
    line("ALL COUNTED DAYS", days)
    line("DAYS WHERE A REFUSAL FIRED", treated)
    print("\nday by day, where a refusal fired:")
    for d in treated:
        b, v = acc(B, d), acc(V, d)
        # same trade whatever its size: the account is all-in, so an earlier extra trade changes the lots of later ones
        sig2 = lambda t: tuple(t.get(k) for k in ("time_in", "time_out", "src", "strike", "rr", "entry", "exit"))
        sb, sv = {sig2(t) for t in b["trades"]}, {sig2(t) for t in v["trades"]}
        print(f"  {d}: as it is {b['day_pct']:+6.1f} % in {len(b['trades'])} trades; off {v['day_pct']:+6.1f} % in "
              f"{len(v['trades'])} trades; difference {v['day_pct'] - b['day_pct']:+.1f}")
        for e in B["days"][d]["blocks"]:
            if any(k in e["why"] for k in OFF):
                print(f"      refused in the baseline: {e['time']} {NAMES.get(e['book'], e['book'])} - {e['why'].split('(')[1][:44]}")
        for t in v["trades"]:
            if sig2(t) not in sb:
                print(f"      only with refusals off: {t['time_in']} -> {t['time_out']} {NAMES.get(t['src'], t['src'])} "
                      f"{t['ret_pct']:+.1f} %  {t['reason'].split(' (')[0][:28]}")
        for t in b["trades"]:
            if sig2(t) not in sv:
                print(f"      only as it is:          {t['time_in']} -> {t['time_out']} {NAMES.get(t['src'], t['src'])} "
                      f"{t['ret_pct']:+.1f} %  {t['reason'].split(' (')[0][:28]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
