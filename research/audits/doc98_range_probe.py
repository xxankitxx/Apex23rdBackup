"""Exercise the actual new mixin on causal spot prefixes, with a fixed candidate."""
import json
from pathlib import Path
from types import SimpleNamespace as NS
import numpy as np
from apex.engine.council.c20_9y import _YMixin

class Core:
    def on_second(self,i,D,pos): return ('BUY',25500,'CE','probe')
    def _veto(self,why): self.reason=why; return None
class Probe(_YMixin,Core):
    def _y_upto(self,i,D): pass
    def _iv_rich(self,i,D): return False

p=Path('research/audits/doc98_results')
spot=np.load(p/'spot_23nov.npz')['spot']
checks=json.loads((p/'causal_range_checks.json').read_text())['checks']
out=[]
for row in checks:
 s=Probe(); s._y_day='2026-11-23'; s.y_vetoes=[]; s.reason=None
 result=s.on_second(row['trigger_row'],NS(day=s._y_day,dte0=True,spot=spot),None)
 out.append(dict(time_in=row['time_in'],source=row['src'],actual_mixin_result=result,veto=s.reason,production_class_has_mixin=row['class_has_veto']))
(p/'actual_mixin_probes.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps(out,indent=2))
