import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from apex.conductor import diary, account_sim
from apex.engine import conductor as cond

days_books, _ = diary.load_days('data/paper')
pool = cond.load_pool()

target_days = ['2026-11-02', '2026-11-03', '2026-11-06', '2026-11-11', '2026-11-12']

upgraded_res = account_sim.simulate({d: days_books[d] for d in target_days}, pool, asof='all')
prior_res = account_sim.simulate({d: days_books[d] for d in target_days}, pool, asof='all', policy='v1')

for d in target_days:
    print('='*80)
    print(f"DAY: {d}")
    print(f"Prior Conductor PnL: {prior_res[d]['pnl_rs']} ({prior_res[d]['n']} trades)")
    for t in prior_res[d]['trades']:
        ret = t.get('ret_pct', 0.0)
        bk = t.get('src') or t.get('book')
        print(f"  [Prior] book={bk} t_in={t.get('time_in')} entry={t['entry']} exit={t['exit']} ret={ret:.1f}% pnl={t['pnl_rs']} reason={t.get('reason')}")
    print(f"Upgraded Ensemble PnL: {upgraded_res[d]['pnl_rs']} ({upgraded_res[d]['n']} trades)")
    for t in upgraded_res[d]['trades']:
        ret = t.get('ret_pct', 0.0)
        bk = t.get('src') or t.get('book')
        print(f"  [Upgraded] book={bk} t_in={t.get('time_in')} entry={t['entry']} exit={t['exit']} ret={ret:.1f}% pnl={t['pnl_rs']} reason={t.get('reason')}")
