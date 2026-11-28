import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from apex.conductor import diary, account_sim
from apex.engine import conductor as cond

days_books, _ = diary.load_days('data/paper')
pool = cond.load_pool()

target_days = ['2026-11-02', '2026-11-03', '2026-11-11', '2026-11-12']
upgraded_res = account_sim.simulate({d: days_books[d] for d in target_days}, pool, asof='all')

print("Analyzing losing trades on underperforming days:")
for d in target_days:
    print(f"\n{'='*70}\nDATE: {d}")
    for t in upgraded_res[d]['trades']:
        pnl = t.get('pnl_rs', 0)
        ret = t.get('ret_pct', 0)
        if pnl < 0:
            w = t.get('weather_trig') or {}
            er30 = w.get('er30')
            er60 = w.get('er60')
            chop30 = w.get('chop30')
            chop60 = w.get('chop60')
            speed15 = w.get('speed15')
            theta_ratio = w.get('theta_ratio')
            mv300 = w.get('mv300')
            wmove60 = w.get('wmove60')
            bn300 = w.get('bn300')
            print(f"  Trade {t.get('time_in')} {t.get('src')} {t.get('key').split('|')[4]} PnL: {pnl:+,.0f} ({ret:+.1f}%) | ER30={er30} ER60={er60} chop30={chop30} theta_rat={theta_ratio} mv300={mv300} wmove60={wmove60} bn300={bn300}")
