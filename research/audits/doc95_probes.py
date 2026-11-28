"""Read-only diagnostic probes for correction verification."""
import json
from pathlib import Path
from types import SimpleNamespace as NS
import numpy as np
from apex.engine.voice import Voice
from apex.engine.council import adv_expand as A

out = {}
ad = NS(strat=object(), D=NS(dte0=False))
eng = NS(conductor=NS(day='2026-11-24', regime_mode=True,
                     members=[{'book':'adv_expand'}]),
         dte0=False, _council_ad={'adv_expand':ad})
out['normal_expansion_voice_lead'] = Voice()._lead(eng)[0]
eng.dte0 = True
out['expiry_expansion_voice_lead'] = Voice()._lead(eng)[0]
s = A.Strategy()
s.x = dict(A.NORM)
s.fnow = 25000.
s.best = None
pos = dict(rr='CE', j=0, entry=100., i_in=0, peak_bid=100.)
out['infinite_bid_exit'] = s._exit(1, NS(bid=np.full((2,1),np.inf)), pos)
out['infinite_bid_peak'] = pos['peak_bid']
out['out_of_bounds_exit'] = s._exit(2, NS(bid=np.ones((1,1))), pos)
out['be_floor_at_10pct_peak'] = s._floor(100., .10, False)
out['be_exit_at_102'] = s._exit(1, NS(bid=np.full((2,1),102.)),dict(pos,peak_bid=110.))
D = NS(atm=lambda i:25000,col={(25000,'CE'):0},ask=np.full((2,1),np.inf),
       age=np.zeros((2,1)),delta=np.full((2,1),.52))
out['infinite_ask_picker'] = s._pick(1,D,'CE')
Path('research/audits/doc95_results/probes.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps(out,indent=2))
