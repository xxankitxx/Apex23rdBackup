import json, sys
D=json.load(open(sys.argv[1])); flt=sys.argv[2] if len(sys.argv)>2 else ""
for nm,r in D.items():
    if flt and flt not in nm: continue
    print(f"{nm[:60]:60s} L{r['lost']}/{r['trades']} x{r['x']:.2f} f{r['x_first18']:.2f} l{r['x_last18']:.2f} lv{r['x_live']:.2f} c{r['x_costs']:.2f} nb{r['x_nobig']:.2f} B{r['big']} ref{r['refused']} d{r['days'][:2]} {'STRICT' if r['strict'] else ('PASS' if r['passes'] else '')}")
