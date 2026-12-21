import json, lib
from lib import R
for mins in (60, 180):
    log = []
    by, ref = R.run(lib.make_rule(mins, log=log))
    print(lib.show(f"rest {mins}", lib.figures(by, ref)))
    for o in sorted(log, key=lambda o: -o["ret"]):
        print(f"  {o['day']} {o['book']:11s} {o['side']} ret {o['ret']:7.1f} mins {o['mins']:5.1f} mv_in {o['mv_in']:7.1f} mv_out {o['mv_out']:7.1f} worst {o['worst_since']:7.1f} ext {o['from_ext']:6.1f} "
              f"bid {o['bid_rec'] if o['bid_rec'] is None else round(o['bid_rec'],1)} dS {o['dS'] if o['dS'] is None else round(o['dS'],2)} aw {int(o['acct_win'])} fw {int(o['four_win'])} loss {o['loss_pct']:.1f}")
by, ref = R.run(None); print(lib.show("four", lib.figures(by, ref)))
