"""Tables from rows_*.json.  py -3.13 show.py <set> [n]"""
import json, os, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__))
def load(sets=None):
    r = {}
    for f in glob.glob(os.path.join(HERE, "rows_*.json")):
        s = os.path.basename(f)[5:-5]
        if sets is None or s in sets:
            r.update(json.load(open(f)))
    return r
ALL = load(); BG = ALL["L|ts_c20_9y|B1|bg"]; FOUR = ALL["L|ts_c20_9y|B1|plain"]
def beats(v, b=BG):
    return [v[k][2] > b[k][2] for k in ("first18", "last18", "live10", "real_costs")]
def line(n, v):
    a = v["all36"]; b = beats(v); x = v.get("extra_trades"); d = v["vs_bg"]
    return (f"{n:40s} L{a[0]:3d}/{a[1]:3d} {a[2]/1e7:8.2f}cr live {v['live10'][2]:>9,d} ({v['live10'][0]}/{v['live10'][1]}) f18 {v['first18'][2]/1e5:6.1f}L l18 {v['last18'][2]/1e7:5.2f}cr "
            f"nobig {v['no_big_days'][2]/1e7:5.2f}cr costs {v['real_costs'][2]/1e7:4.2f}cr fall {a[3]:.0f} ref {v['refused']} d4 {v['days_vs_four'][:2]} "
            f"beats {''.join('Y' if q else '-' for q in b)} +{d['added']}/-{d['dropped']} dBG {d['better']}/{d['worse']}" + (f" x{x}" if x else ""))
if __name__ == "__main__":
    s = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 15; R = load({s}); 
    print(line("four", FOUR)); print(line("four+B+G", BG)); print(len(R), "rows")
    bg = {k: v for k, v in R.items() if not k.endswith("plain")}
    w = [k for k, v in bg.items() if all(beats(v))]; print("beat four+B+G on first18, last18, live, real costs together:", len(w))
    for k in sorted(w, key=lambda k: -bg[k]["all36"][2]): print(" ", line(k, bg[k]))
    print("-- by money"); [print(line(k, bg[k])) for k in sorted(bg, key=lambda k: -bg[k]["all36"][2])[:n]]
    print("-- by fewest losers"); [print(line(k, bg[k])) for k in sorted(bg, key=lambda k: (bg[k]["all36"][0], -bg[k]["all36"][2]))[:n]]
    print("-- by real costs"); [print(line(k, bg[k])) for k in sorted(bg, key=lambda k: -bg[k]["real_costs"][2])[:n]]
