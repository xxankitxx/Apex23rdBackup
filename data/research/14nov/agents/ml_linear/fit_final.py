"""freeze a model on ALL found normal days (per block): stable-feature selection, ridge, threshold = the (1-q)
quantile of the block's in-sample predictions. Writes model_<name>.json for gen_ml.py.
Usage: py -3.13 fit_final.py A   (all blocks, price + interaction features, q 0.03)
       py -3.13 fit_final.py B   (10:00-11:30 block only, price features + signed squares, q 0.05)"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import cv as C
import feats as FT

CFG = {
    "A": dict(blocks=list(C.BLOCKS), feats=C.BASE + C.DER, q=0.03, alpha=50.0, cmin=0.02, allow=1),
    "B": dict(blocks=["B2"], feats=C.BASE + ["m15sq", "m30sq", "m60sq"], q=0.05, alpha=50.0, cmin=0.02, allow=1),
}


def main(name):
    cfg = CFG[name]
    T = C.load("found")
    model = {"normal": {}}
    for b in cfg["blocks"]:
        a, z = C.BLOCKS[b]
        tb = T[(T.minute >= a) & (T.minute <= z)]
        X, y, side, meta = C.stack(tb, cfg["feats"])
        keep = C.stable(X, y, meta.month.to_numpy(), cmin=cfg["cmin"], allow=cfg["allow"])
        if not keep:
            continue
        m = C.Ridge(cfg["alpha"]).fit(X[:, keep], y)
        p = m.predict(X[:, keep])
        model["normal"][b] = dict(minutes=[a, z], feats=[cfg["feats"][j] for j in keep], mu=m.mu.tolist(), sd=m.sd.tolist(),
                                  b0=float(m.b0), w=m.w.tolist(), thr=float(np.quantile(p[np.isfinite(p)], 1 - cfg["q"])), kind="ridge")
        print(b, [(cfg["feats"][j], round(float(w), 2)) for j, w in zip(keep, m.w)], "thr", round(model["normal"][b]["thr"], 2))
    model["cfg"] = {k: v for k, v in cfg.items() if k != "feats"}
    json.dump(model, open(os.path.join(C.HERE, f"model_{name}.json"), "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
