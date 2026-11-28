"""s17: the candidate's filler (lvl_trail_re) and its leader (st15_c20_9y / c20_9y), live record against replay, trade
by trade, on 11, 12, 13 Nov (9 Nov apart: the live engine froze at noon that day)."""
import json, os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab

ROOT = r"D:\ApexOptions"
B = lab.books_by_day()
for day in ("2026-11-09", "2026-11-11", "2026-11-12", "2026-11-13"):
    assert day not in lab.SEALED
    live = json.load(open(os.path.join(ROOT, "data", "paper", f"{day}.json"), encoding="utf-8"))
    for book in ("lvl_trail_re", "c20_9y", "st15_c20_9y"):
        lt = [t for t in (live.get(book) or {}).get("trades") or [] if t.get("exit") is not None]
        rt_ = B[day].get(book, {}).get("trades", [])
        print(f"\n{day} {book}: live {len(lt)} trades, replay {len(rt_)} trades")
        if day == "2026-11-09" and book != "st15_c20_9y":
            print("   (9 Nov: only the counts; the live engine froze at noon)")
            continue
        for src, trs in (("live  ", lt), ("replay", rt_)):
            for t in trs:
                w = t.get("weather_trig") or {}
                print(f"   {src} trig {t.get('trigger_time') or ''} in {t.get('time_in')} out {t.get('time_out')} {str(t.get('key')).split('|', 3)[-1]:10s} entry {t.get('entry'):7.2f} exit {t.get('exit'):7.2f} "
                      f"ret {t.get('ret_pct'):+6.1f}  {str(t.get('reason'))[:22]:22s} vwap_side_with {w.get('vwap_side_with')}  why {str(t.get('why'))[:40]}")
    del live
