"""a06 stage 1: every outside book as the filler, one window setting per call.   py -3.13 p1_scan.py <mode> [start]"""
import json, os, sys, time
import fkit as F
BK, K = F.BK, F.K; HERE = F.HERE; t0 = time.time()
MODES = {"a_same": dict(mode="a", a_side="same"), "a_any": dict(mode="a", a_side="any"), "a_other": dict(mode="a", a_side="other"), "b": dict(mode="b"),
         "c15_any": dict(mode="c", c_min=15), "c30_any": dict(mode="c", c_min=30), "c60_any": dict(mode="c", c_min=60), "c30_same": dict(mode="c", c_min=30, c_side="same"),
         "c60_same": dict(mode="c", c_min=60, c_side="same"), "ab": dict(mode="ab"), "abc": dict(mode="abc", c_min=30), "always": dict(mode="always")}
if __name__ == "__main__":
    md = sys.argv[1]; path = os.path.join(HERE, "p1_scan.json"); S = json.load(open(path)) if os.path.exists(path) else {}
    base_by, _ = BK.run(BK.CONDUCTORS["four"]); out = S.get(md, {})
    for b in F.OUTSIDE:
        if b in out:
            continue
        by, ref, _ = F.run(b, **MODES[md]); out[b] = F.brief(by, ref, b, base_by)
        if time.time() - t0 > 60:
            print("STOPPED EARLY at", b, len(out)); break
    S[md] = out; json.dump(S, open(path, "w"), indent=0); print(md, len(out), "books", round(time.time() - t0), "s")
