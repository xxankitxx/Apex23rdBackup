"""Run Doc111 calculations with separate outputs; preserve supplied evidence."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from apex import fastlab as FL
import numpy as np
def cached_read_only(day, rebuild=False):
    p = Path(FL.CACHE) / (day + '.npz')
    with np.load(p, allow_pickle=False) as z:
        return FL.Day({k: z[k] for k in z.files})
FL.load_day = cached_read_only
p = ROOT / 'research/audits/doc111_500_agents_verify.py'
src = p.read_text(encoding='utf-8').replace(' / "doc111_results"', ' / "doc113_results"')
exec(compile(src, str(p), 'exec'), {'__name__':'__main__', '__file__':str(p)})
