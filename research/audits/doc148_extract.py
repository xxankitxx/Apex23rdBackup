"""Read paper snapshots without importing the engine. Output a compact reproducible research dataset."""
import csv
import hashlib
import json
import re
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).with_name("doc148_results")
FIRST, LAST = "2026-11-09", "2026-12-18"
BOOKS = "ts_c20_9y spot_orb45 apex_edge noise_brk spot_pb45 ec_noise_brk c20_9y rev_fbreak c20_9s c20_9h".split()
ACCOUNTS = "conductor conductor_four conductor_alpha conductor_s17".split()
FIELDS = """time_in time_out trigger_t t_in t_out qty entry entry_bid entry_ask exit exit_bid exit_ask
strike rr expiry pnl_rs capital_after peak_pts peak_bid worst_pts reason hold_s delta_in iv_in iv_out fut_in fut_out
spot_in fill_delay_s trade_age_in exit_quote_age exit_fill_delay_s trigger_ltp""".split()
WEATHER = ("wmove60 bn60 fn60 nifty60 breadth60_dir hw_fresh_w vwap_z dom_z opt_iv_chg1 strad_chg5 "
           "delta premium spread_pct opt_ask_rs opt_ask5_rs opt_bid5_rs quote_age").split()


def save(file, rows):
    rows = list(rows)
    with (OUT / file).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader()
        w.writerows(rows)


def extract():
    from doc148_study import pnl
    OUT.mkdir(exist_ok=True)
    files, trades, books, checks = [], [], [], []
    def read(f):
        data = f.read_bytes()
        files.append(dict(file=f.relative_to(ROOT).as_posix(), bytes=len(data), sha256=hashlib.sha256(data).hexdigest()))
        return data
    paper = ROOT / "data/paper"
    code = read(ROOT / "apex/engine/summit.py").decode()
    crowd = set(re.search('CROWD_BOOKS = tuple\\("""(.*?)"""', code, re.S)[1].split())
    assert len(crowd) == 115
    for f in sorted(paper.glob("2026-??-??.json")):
        day = f.stem
        if not FIRST <= day <= LAST:
            continue
        j = json.loads(read(f))
        assert not j["conductor"]["pos"]
        for b, a in j.items():
            if not isinstance(a, dict) or "trades" not in a:
                continue
            ts = [t for t in a["trades"] if t.get("exit") is not None and not t.get("adjustment")]
            cash,valid = 100000.,True
            for x in ts:
                if not (0 < (x.get("entry_bid") or 0) <= (x.get("entry_ask") or 0) and
                        0 < (x.get("exit_bid") or 0) <= (x.get("exit_ask") or 0)):
                    valid = False
                    break
                try:
                    cash += pnl(cash,x["entry_ask"],x["exit_bid"],"fees")[1]
                except AssertionError:   # a lot no longer affordable along this fixed sequence
                    valid = False
                    break
            books.append(dict(day=day, account=b, n=len(ts), wins=sum(t["pnl_rs"] > 0 for t in ts),
                              fee_result=round(cash-100000,4) if valid else None,
                              gross=round(sum(t["pnl_rs"] for t in ts), 2), open=bool(a.get("pos"))))
            if b not in BOOKS + ACCOUNTS:
                continue
            cash = 100000.
            last = 0
            for i, t in enumerate(ts):
                if b == "conductor":
                    assert t["t_in"] >= last and t["t_out"] >= t["t_in"]
                    assert abs(t["pnl_rs"] - (t["exit"]-t["entry"])*t["qty"]) < .011
                    cash += t["pnl_rs"]
                    assert abs(cash-t["capital_after"]) < .011
                    last = t["t_out"]
                w, c = t.get("weather_trig") or {}, t.get("conviction") or {}
                rc = c.get("reach") or {}
                trades.append(dict(day=day, account=b, n=i+1, src=t.get("src") or b,
                                  **{k:t.get(k) for k in FIELDS}, **{k:w.get(k) for k in WEATHER},
                                  kind=rc.get("kind"), minutes=rc.get("minutes"), stop_pct=rc.get("stop_pct"),
                                  need20=(rc.get("need") or {}).get("20"), speed=rc.get("one_sigma_pts"),
                                  p20=c.get("p_20"), status=c.get("probability_status")))
            if b == "conductor":
                assert abs(cash - a["capital"]) < .011
        if day < "2026-12-01":
            continue
        for s in read(paper / ("conductor_"+day+".jsonl")).splitlines():
            a = json.loads(s)
            if a["event"] not in ("summit", "occupied", "lost_priority", "rule_block"):
                continue
            b, now = a.get("book"), a["t"]
            opts = [x for x in j.get(b,{}).get("trades",[]) if x.get("key")==a.get("key") and
                    abs((x.get("trigger_t") or x["t_in"])-now)<1.5]
            t = opts[0] if len(opts)==1 else {}
            z = dict(day=day,time=a["time"],event=a["event"],book=b,key=a.get("key"),passed=a.get("took"),
                     reason=a.get("why"),matched=len(opts),source_return=t.get("ret_pct"))
            if "crowd_60" in a or "crowd_15_lost" in a:
                mins = 60 if "crowd_60" in a else 15
                xs = [x for k in crowd for x in j.get(k,{}).get("trades",[]) if x.get("rr")==a["side"] and
                      not x.get("adjustment") and now-60*mins <= x["t_out"] <= now]
                keys = Counter((x["key"],int(x.get("trigger_t") or x["t_in"])) for x in xs)
                z.update(minutes=mins,votes=len(xs),wins=sum(x["exit"]>x["entry"] for x in xs),
                         distinct_contract_seconds=len(keys),largest_cluster=max(keys.values(),default=0),
                         logged=str(a.get("crowd_60",a.get("crowd_15_lost"))))
            checks.append(z)
        print(day,flush=True)
    for k in ("rest17dec/pick.json","rest17dec/pick_days.json","walkforward17dec/wf.json"):
        read(ROOT / "research" / k)
    for k in ("win_chance","win_chance_rows"):
        read(ROOT / "data/learning" / (k+".json"))
    save("sources.csv",files)
    save("summit.csv",checks)
    save("books.csv",books)
    save("orders.csv",trades)


if __name__ == "__main__":
    extract()
