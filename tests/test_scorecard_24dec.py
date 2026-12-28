"""24 Dec: the daily live scorecard (apex/conductor/scorecard.py) on constructed journals in a tmp folder.
Nothing here reads or writes the real data folder: every call passes data_dir=tmp."""
import json
import os
import subprocess
import sys

from apex.conductor import scorecard as sc

K1 = "NIFTY|OPT|2026-12-29|25450|CE"
K2 = "NIFTY|OPT|2026-12-29|25400|PE"


def _write(data, account, day, lines):
    d = os.path.join(str(data), "paper")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, f"{account}_{day}.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for ln in lines:
            f.write((ln if isinstance(ln, str) else json.dumps(ln)) + "\n")


def _entry(time, key, book, px):
    return {"time": time, "event": "entry", "book": book, "key": key, "entry": px, "lots": 8}


def _exit(time, key, book, px, pnl, ret, cap, net=None, fees=None, **extra):
    o = {"time": time, "event": "exit", "book": book, "key": key, "exit": px, "reason": "TEST", "pnl_rs": pnl,
         "ret_pct": ret, "capital": cap}
    if net is not None:
        o.update(fill_entry=px, fill_exit=px, fees_rs=fees or 0.0, net_rs=net)
    o.update(extra)
    return o


def _row(card, account):
    return next(r for r in card["today"] if r["account"] == account)


def test_true_fill_day_uses_net_rs_and_falls_back_to_capital(tmp_path):
    # the 23 Dec shape: the second exit line has no net_rs, so its result is the change in the capital column
    _write(tmp_path, "conductor", "2026-12-24", [
        {"time": "08:15:28", "event": "flat", "why": "flat: data blackout"},
        _entry("09:24:01", K1, "noise_brk", 173.65),
        _exit("09:31:20", K1, "noise_brk", 154.1, -10166.0, -11.258, 89413.38, net=-10586.62, fees=241.87),
        _entry("09:33:48", K2, "apex_edge", 173.45),
        _exit("09:46:28", K2, "apex_edge", 208.5, 18226.0, 20.208, 108273.4),
    ])
    card = sc.build("2026-12-24", str(tmp_path))
    live = _row(card, "conductor")
    assert (live["trades"], live["lost"], live["won"]) == (2, 1, 1)
    assert [t["net_rs"] for t in live["trade_list"]] == [-10586.62, 18860.02]
    assert [t["estimated"] for t in live["trade_list"]] == [False, True]
    assert live["estimated"] == 1 and live["net_rs"] == 8273.40 and live["end_capital"] == 108273.4
    assert live["worst_rs"] == -10586.62
    text = sc.render(card)
    assert "Live account: 1 lost, 1 won, +₹8,273 after charges (1 estimated)." in text
    assert "estimated from the capital column" in text
    assert "−₹10,586.62" in text and "+₹18,860.02" in text


def test_account_without_trades_and_missing_accounts(tmp_path):
    _write(tmp_path, "conductor", "2026-12-24", [{"time": "09:15:00", "event": "flat", "why": "x"}])
    _write(tmp_path, "conductor_y23", "2026-12-24", [
        _entry("10:00:00", K1, "b", 100.0), _exit("10:05:00", K1, "b", 90.0, -5000.0, -10.0, 94800.0, net=-5200.0)])
    _write(tmp_path, "conductor_zz", "2026-12-24", [{"time": "09:15:00", "event": "flat", "why": "x"}])   # no trades
    _write(tmp_path, "trial_x", "2026-12-24", [
        _entry("10:00:00", K1, "b", 100.0), _exit("10:05:00", K1, "b", 110.0, 5000.0, 10.0, 104800.0, net=4800.0)])
    card = sc.build("2026-12-24", str(tmp_path))
    names = [r["account"] for r in card["today"]]
    # live first, then the four shadows in their order (present or not), then others that traded; no-trade others left out
    assert names == ["conductor", "conductor_y23", "conductor_pf", "conductor_p4", "conductor_pp", "conductor_pl", "trial_x"]
    live = _row(card, "conductor")
    assert live["trades"] == 0 and live["net_rs"] == 0 and live["end_capital"] == 100000.0 and live["worst"] is None
    assert not _row(card, "conductor_pf")["has_journal"]
    assert card["verdict"] == ("Live account: no trades. "
                               "The live rules of 23 December on the same day: 1 lost, 0 won, −₹5,200 after charges.")
    assert "no journal for this day" in sc.render(card)


def test_malformed_lines_are_skipped_and_counted(tmp_path):
    _write(tmp_path, "conductor", "2026-12-24", [
        _entry("09:24:01", K1, "b", 100.0),
        '{"time": "09:25:00", "event": "exit", "book": "b", "key": "NIFTY|OPT',      # cut off mid-line
        "not json at all",
        "[1, 2, 3]",
        '{"event": "exit", "capital": }',
        _exit("09:31:20", K1, "b", 110.0, 5000.0, 10.0, 104800.0, net=4800.0, capital_note=None),
        {"time": "09:40:00", "event": "exit", "book": "b", "key": K2},                # an exit with nothing in it
    ])
    _write(tmp_path, "conductor", "2026-12-25", ["garbage", _entry("09:24:01", K1, "b", 100.0),
                                                 _exit("09:31:20", K1, "b", 110.0, 5000.0, 10.0, 104800.0, net=4800.0)])
    card = sc.build("2026-12-25", str(tmp_path))
    assert card["bad_lines"] == {"today": 1, "earlier_days": 4}
    card = sc.build("2026-12-24", str(tmp_path))
    live = _row(card, "conductor")
    assert live["bad_lines"] == 4 and card["bad_lines"]["today"] == 4
    assert live["trades"] == 2 and live["net_rs"] == 4800.0          # the empty exit counts 0 and is marked estimated
    assert live["trade_list"][1]["estimated"] and live["trade_list"][1]["net_rs"] == 0.0
    assert "4 unreadable lines skipped" in sc.render(card)


def test_best_point_from_path_lines_and_absent(tmp_path):
    _write(tmp_path, "conductor", "2026-12-24", [
        _entry("09:24:01", K1, "b", 100.0),
        {"time": "09:25:00", "event": "path", "key": K1, "book": "b", "bid": 104.0, "last": 104.5, "best_prem": 106.0,
         "ret_pct": 4.5, "acct_pct": 4.0, "held_s": 59},
        {"time": "09:26:00", "event": "path", "key": K1, "book": "b", "bid": 118.0, "last": 119.0, "best_prem": 120.0,
         "ret_pct": 19.0, "acct_pct": 18.0, "held_s": 119},
        {"time": "09:27:00", "event": "path", "key": K1, "book": "b", "bid": 108.0, "last": 109.0, "best_prem": 120.0,
         "ret_pct": 9.0, "acct_pct": 8.0, "held_s": 179},
        {"time": "09:27:30", "event": "path", "key": K2, "book": "b", "last": 500.0, "best_prem": 500.0},  # other key
        _exit("09:31:20", K1, "b", 105.0, 2600.0, 5.0, 102400.0, net=2400.0),
        _entry("10:00:00", K2, "b", 200.0),
        _exit("10:05:00", K2, "b", 180.0, -10000.0, -10.0, 92200.0, net=-10200.0),
        _entry("11:00:00", K1, "b", 100.0),
        {"time": "11:01:00", "event": "path", "key": K1, "book": "b", "bid": 96.0, "last": 97.0},    # no best_prem
        _exit("11:05:00", K1, "b", 104.0, 2000.0, 4.0, 94000.0, net=1800.0),
    ])
    card = sc.build("2026-12-24", str(tmp_path))
    t1, t2, t3 = _row(card, "conductor")["trade_list"]
    assert (t1["best_prem"], t1["best_time"], t1["best_pct"], t1["given_back_pct"]) == (120.0, "09:26:00", 20.0, 15.0)
    assert t1["given_back_rs"] == 7800.0                                  # 520 units x 15 points
    assert t2["best_pct"] is None and t2["given_back_pct"] is None        # no path lines: not recorded
    assert (t3["best_prem"], t3["best_time"], t3["given_back_pct"]) == (104.0, "11:05:00", 0.0)   # the exit was the best
    text = sc.render(card)
    assert "Best point +20.00 % at 09:26:00 (rule); gave back 15.00 points of premium % (₹7,800 rule)." in text
    assert "Best point: not recorded." in text
    assert "_paths" not in json.dumps(card)


def test_running_record_keeps_rule_price_days_apart(tmp_path):
    def day(acct, d, cap_after, net=None):
        pnl = cap_after - 100000.0 if net is None else net + 300.0
        _write(tmp_path, acct, d, [_entry("09:30:00", K1, "b", 100.0),
                                   _exit("09:40:00", K1, "b", 101.0, pnl, 1.0, cap_after, net=net)])
    day("conductor", "2026-12-21", 150000.0)                 # rule prices, no charges
    day("conductor", "2026-12-22", 80000.0)
    day("conductor", "2026-12-23", 105000.0, net=5000.0)     # true fills, before the record starts
    day("conductor", "2026-12-24", 110000.0, net=10000.0)
    day("conductor", "2026-12-25", 90000.0, net=-10000.0)
    day("conductor", "2026-12-28", 120000.0, net=20000.0)    # after DAY: must not be read into the 25 Dec card
    day("conductor_y23", "2026-12-24", 95000.0, net=-5000.0)
    day("conductor_y23", "2026-12-25", 99000.0, net=-1000.0)
    card = sc.build("2026-12-25", str(tmp_path))
    rec = card["record"]
    assert rec["days"] == ["2026-12-24", "2026-12-25"]
    live = next(r for r in rec["rows"] if r["account"] == "conductor")
    assert (live["days"], live["losing_days"], live["winning_days"], live["trades"], live["lost"], live["won"]) == \
        (2, 1, 1, 2, 1, 1)
    assert live["net_rs"] == 0.0 and live["compounded"] == 99000.0          # 1 lakh x 1.10 x 0.90
    assert live["vs_baseline"] == {"days": 2, "better": 1, "worse": 1, "same": 0}
    base = next(r for r in rec["rows"] if r["account"] == "conductor_y23")
    assert base["vs_baseline"] is None and base["losing_days"] == 2
    assert rec["true_fill_before_record"]["days"] == ["2026-12-23"]
    assert rec["true_fill_before_record"]["rows"][0]["net_rs"] == 5000.0
    old = rec["rule_prices"]
    assert old["days"] == ["2026-12-21", "2026-12-22"]
    assert old["rows"][0]["net_rs"] == 30000.0 and old["rows"][0]["compounded"] == 120000.0
    assert old["rows"][0]["estimated"] == 0                                 # rule-price days are labelled, not "estimated"
    text = sc.render(card)
    assert "## 2. Running record since 2026-12-24 (after charges)" in text
    assert "rule prices, no charges (2 days, 2026-12-21 to 2026-12-22" in text
    assert "better on 1 days, worse on 1" in text
    # a rule-price day's own card says so and is never "after charges"
    old_card = sc.build("2026-12-22", str(tmp_path))
    assert old_card["verdict"].startswith("Live account: 1 lost, 0 won, −₹20,000 at rule prices, no charges.")
    assert old_card["record"]["rows"] == [] and "No days yet." in sc.render(old_card)


def test_turned_away_signals_and_the_books_own_trade(tmp_path):
    _write(tmp_path, "conductor", "2026-12-24", [
        {"time": "09:33:46", "event": "rule_block", "book": "spot_pb45", "key": K1, "why": "summit: filler rule"},
        {"time": "10:47:54", "event": "occupied", "book": "apex_edge", "key": K2, "by": "spot_orb45", "since": "10:22:22"},
        {"time": "11:00:00", "event": "rule_block", "book": "noise_brk", "key": K1, "why": "summit: quiet start"},
        {"time": "12:00:00", "event": "rule_block", "book": "spot_pb45", "key": K1, "why": "summit: filler rule"},
    ])
    learn = tmp_path / "learning"
    learn.mkdir()
    rows = [
        {"day": "2026-12-23", "book": "spot_pb45", "trades": [{"time_in": "09:33:48", "time_out": "09:40:00", "key": K1,
                                                               "ret_pct": 99.0, "reason": "wrong day"}]},
        {"day": "2026-12-24", "book": "spot_pb45", "trades": [
            {"time_in": "09:33:48", "time_out": "09:48:39", "key": K1, "ret_pct": 8.01, "pnl_rs": 100.0, "reason": "LOCK"},
            {"time_in": "09:33:49", "time_out": "09:50:00", "key": K2, "ret_pct": -50.0, "reason": "other contract"}]},
        {"day": "2026-12-24", "book": "apex_edge", "trades": []},
    ]
    (learn / "days.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\nbroken line\n", encoding="utf-8")
    card = sc.build("2026-12-24", str(tmp_path))
    r1, r2, r3, r4 = card["refusals"]
    assert (r1["kind"], r1["book_trade_status"], r1["book_trade"]["ret_pct"]) == ("turned away", "found", 8.01)
    assert (r2["kind"], r2["why"], r2["book_trade_status"]) == \
        ("skipped", "already holding spot_orb45 since 10:22:22", "no matching trade")
    assert r3["book_trade_status"] == "no record" and r3["book_trade"] is None      # the book has no row for the day
    assert r4["book_trade_status"] == "no matching trade"                            # same contract, hours later
    text = sc.render(card)
    assert "09:33:48 to 09:48:39: +8.01 %; out on: LOCK" in text and "not on file" in text
    # with no days.jsonl at all the card still builds and says the record is not on file yet
    os.remove(learn / "days.jsonl")
    card = sc.build("2026-12-24", str(tmp_path))
    assert all(r["book_trade_status"] == "no record" for r in card["refusals"])
    assert "not on file yet" in sc.render(card)


def test_save_main_and_latest_day(tmp_path, capsys):
    _write(tmp_path, "conductor", "2026-12-24", [_entry("09:30:00", K1, "b", 100.0),
                                                 _exit("09:40:00", K1, "b", 110.0, 5000.0, 10.0, 104800.0, net=4800.0)])
    _write(tmp_path, "conductor", "2026-12-23", [])
    _write(tmp_path, "conductor_zz", "2026-12-29", [])           # a later day of another account: live account decides
    paper = tmp_path / "paper"
    (paper / "events_2026-12-30.jsonl").write_text("{}\n", encoding="utf-8")      # not an account journal
    before = sorted(os.listdir(paper))
    assert sc.main(["--data", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "# Scorecard 2026-12-24" in out and "Saved:" in out
    folder = tmp_path / "conductor" / "scorecards"
    assert sorted(os.listdir(folder)) == ["read_days.json", "scorecard_2026-12-24.json", "scorecard_2026-12-24.md"]
    saved = json.loads((folder / "scorecard_2026-12-24.json").read_text(encoding="utf-8"))
    assert saved["day"] == "2026-12-24" and saved["today"][0]["net_rs"] == 4800.0
    assert (folder / "scorecard_2026-12-24.md").read_text(encoding="utf-8").startswith("# Scorecard 2026-12-24\n")
    assert sorted(os.listdir(paper)) == before                    # read-only on the journals
    # --no-save writes nothing; a second saved run replaces the files in place
    assert sc.main(["2026-12-23", "--data", str(tmp_path), "--no-save"]) == 0
    assert sc.main(["2026-12-24", "--data", str(tmp_path)]) == 0
    assert sorted(os.listdir(folder)) == ["read_days.json", "scorecard_2026-12-24.json", "scorecard_2026-12-24.md"]


def test_rupee_text():
    assert sc.rupees(5083.38) == "+₹5,083" and sc.rupees(-1200) == "−₹1,200"
    assert sc.rupees(-10586.62, 2) == "−₹10,586.62" and sc.rupees(150771.4) == "+₹1,50,771"
    assert sc.rupees(105083.38, 2, sign=False) == "₹1,05,083.38" and sc.rupees(12345678.996, 2) == "+₹1,23,45,679.00"
    assert sc.rupees(-0.001, 2) == "+₹0.00" and sc.rupees(None) == "-"


def test_import_pulls_in_no_engine_and_no_config():
    code = ("import sys; import apex.conductor.scorecard; "
            "bad=[m for m in sys.modules if m in ('apex.config','apex.engine_main','numpy') or m.startswith('apex.engine')]; "
            "print(bad); sys.exit(1 if bad else 0)")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    r = subprocess.run([sys.executable, "-B", "-c", code], cwd=root, env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_launcher_scorecard_step_never_raises(capsys, tmp_path):
    """23 Dec: the launcher writes the scorecard after a live session; a failure there must only be printed."""
    import run_apex

    def boom(*a, **k):
        raise OSError("no python")
    run_apex.scorecard_after_close(str(tmp_path), run=boom)
    assert "scorecard not written: OSError" in capsys.readouterr().out

    class R:
        returncode, stdout = 0, "# Scorecard 2026-12-24\n\nLive account: 1 lost, 0 won.\n"
    seen = {}
    run_apex.scorecard_after_close(str(tmp_path), run=lambda cmd, **k: seen.update(cmd=cmd, k=k) or R())
    out = capsys.readouterr().out
    assert "scorecard: Live account: 1 lost, 0 won." in out
    assert seen["cmd"][2:5] == ["-m", "apex.conductor.scorecard", "--data"] and seen["k"]["timeout"] == 120


# ── 23 Dec night: a whole constructed 24 Dec for the five accounts, the cost table, the quick read of old days ──────
FIVE = ("conductor", "conductor_y23", "conductor_pf", "conductor_p4", "conductor_pp", "conductor_pl")


def _trade(t_in, t_out, key, book, rule_in, rule_out, fill_in, fill_out, fees, cap, bests=(), reason="TEST", units=650):
    """an entry, its path lines (time, running best) and its exit, in the shape conductor.py writes from 24 Dec;
    returns (lines, capital after)."""
    net = round((fill_out - fill_in) * units - fees, 2)
    out = [_entry(t_in, key, book, rule_in)]
    out += [{"time": t, "event": "path", "book": book, "key": key, "bid": b - 1.0, "bid_basis": "sweep", "last": b - 0.5,
             "best_prem": b, "ret_pct": 0.0, "held_s": 60.0, "age": 0.0, "acct_pct": 0.0} for t, b in bests]
    out.append({"time": t_out, "event": "exit", "book": book, "rule": None, "key": key, "exit": rule_out, "reason": reason,
                "pnl_rs": round((rule_out - rule_in) * units, 2), "ret_pct": round(100 * (rule_out / rule_in - 1), 3),
                "capital": round(cap + net, 2), "fill_entry": fill_in, "fill_exit": fill_out, "fill_in": "sweep",
                "fill_out": "sweep", "fees_rs": fees, "net_rs": net})
    return out, round(cap + net, 2)


def _five_accounts(data):
    """Pullback +20 % then an Opening-range loser; the shadows differ as their rules do."""
    a = ("09:33:48", "09:46:28", K2, "apex_edge", 100.0, 120.0, 100.2, 119.6, 270.0)
    b = ("10:22:22", "10:58:05", K1, "spot_orb45", 150.0, 135.0, 150.1, 134.7, 280.0)
    up = [("09:34:48", 104.0), ("09:40:48", 123.0), ("09:45:48", 123.0)]
    dn = [("10:23:22", 151.0), ("10:40:22", 166.5), ("10:57:22", 166.5)]
    for acct in FIVE:
        cap, lines = 100000.0, []
        got, cap = _trade(*a, cap, up)
        lines += got
        if acct == "conductor_y23":                        # yesterday's account refuses the second signal
            lines.append({"time": "10:22:20", "event": "rule_block", "book": "spot_orb45", "key": K1, "why": "summit: x"})
        elif acct == "conductor_pf":                       # the profit floor sells it at +3 %, naming its best price
            got, cap = _trade(*b[:1], "10:45:00", *b[2:5], 154.5, 150.1, 154.3, 280.0, cap, dn[:2])
            got[-1]["best_prem"] = 167.0
            lines += got
        else:
            got, cap = _trade(*b, cap, dn)
            lines += got
        _write(data, acct, "2026-12-24", lines)


def test_five_accounts_on_24_dec_side_by_side_with_their_costs(tmp_path):
    _five_accounts(tmp_path)
    card = sc.build("2026-12-24", str(tmp_path))
    rows = {r["account"]: r for r in card["today"]}
    assert list(rows) == list(FIVE) and all(r["has_journal"] and not r["estimated"] and not r["still_open"] for r in rows.values())
    # money: Pullback (19.4 x 650 - 270) = 12,340; Opening range (-15.4 x 650 - 280) = -10,290; the floor (4.2 x 650 - 280) = 2,450
    assert {a: r["net_rs"] for a, r in rows.items()} == {
        "conductor": 2050.0, "conductor_y23": 12340.0, "conductor_pf": 14790.0, "conductor_p4": 2050.0, "conductor_pp": 2050.0,
        "conductor_pl": 2050.0}
    assert all(r["end_capital"] == 100000.0 + r["net_rs"] for r in rows.values())
    # best point and what was given back, at rule prices
    t1, t2 = rows["conductor"]["trade_list"]
    assert (t1["best_prem"], t1["best_time"], t1["best_pct"], t1["given_back_pct"], t1["given_back_rs"]) == \
        (123.0, "09:40:48", 23.0, 3.0, 1950.0)
    assert (t2["best_pct"], t2["given_back_pct"], t2["given_back_rs"]) == (11.0, 21.0, 20475.0)
    assert rows["conductor_pf"]["trade_list"][1]["best_prem"] == 167.0          # the exit line knew a later high
    # the cost table adds up: rule prices + fills + charges = after charges
    c = rows["conductor"]["costs"]
    assert (c["rule_rs"], c["fills_rs"], c["charges_rs"], c["after_rs"], c["cost_rs"]) == (3250.0, -650.0, -550.0, 2050.0, -1200.0)
    for r in rows.values():
        k = r["costs"]
        assert round(k["rule_rs"] + k["fills_rs"] + k["charges_rs"], 2) == k["after_rs"] == r["net_rs"]
        assert k["split"] == k["trades"] == r["trades"]
    # the record and the comparison with yesterday's account
    rec = {r["account"]: r for r in card["record"]["rows"]}
    assert set(rec) == set(FIVE) and rec["conductor"]["cost_rs"] == -1200.0 and rec["conductor"]["cost_trades"] == 2
    assert rec["conductor"]["vs_baseline"] == {"days": 1, "better": 0, "worse": 1, "same": 0}
    assert rec["conductor_pf"]["vs_baseline"]["better"] == 1 and rec["conductor_y23"]["vs_baseline"] is None
    text = sc.render(card)
    assert "| Live account | 2 | +₹3,250 | −₹650 | −₹550 | +₹2,050 | −₹1,200 | −₹1,200 on 2 trades |  |" in text
    assert "| Live pair with a +3 % profit floor | 2 |" in text and "conductor_pf" not in text
    assert ("Live account: 1 lost, 1 won, +₹2,050 after charges. "
            "The live rules of 23 December on the same day: 0 lost, 1 won, +₹12,340 after charges.") in text


def test_cost_table_when_an_exit_line_has_no_split_and_on_rule_price_days(tmp_path):
    _write(tmp_path, "conductor", "2026-12-24", [
        _entry("09:24:01", K1, "b", 100.0), _exit("09:31:20", K1, "b", 90.0, -10000.0, -10.0, 89700.0, net=-10300.0, fees=240.0),
        _entry("09:33:48", K2, "b", 100.0), _exit("09:46:28", K2, "b", 120.0, 18000.0, 20.0, 108500.0)])      # no net_rs
    card = sc.build("2026-12-24", str(tmp_path))
    c = _row(card, "conductor")["costs"]
    assert (c["trades"], c["split"], c["rule_rs"], c["fills_rs"], c["charges_rs"], c["unsplit_rs"], c["cost_rs"], c["after_rs"]) == \
        (2, 1, 8000.0, -60.0, -240.0, 800.0, 500.0, 8500.0)
    assert "1 trade (+₹800) not split into fills and charges" in sc.render(card)
    _write(tmp_path, "conductor", "2026-12-22", [
        _entry("09:24:01", K1, "b", 100.0), _exit("09:31:20", K1, "b", 90.0, -10000.0, -10.0, 90000.0)])
    old = sc.build("2026-12-22", str(tmp_path))                         # a rule-price day has no charges to show
    assert _row(old, "conductor")["costs"] is None and "What charges and order-book fills cost" not in sc.render(old)


def test_best_point_named_by_the_exit_reason_and_capital_that_does_not_add_up(tmp_path):
    _write(tmp_path, "conductor", "2026-12-24", [
        _entry("14:20:09", K1, "b", 50.0),
        {"time": "14:21:09", "event": "path", "key": K1, "book": "b", "last": 55.0, "best_prem": 56.0},
        _exit("14:22:01", K1, "b", 60.0, 6500.0, 20.0, 106000.0, net=6200.0, fees=250.0,
              reason="LOCK (60.00 fell 11.8 % from best 68.00; armed +18 % at 14:21:40)")])
    card = sc.build("2026-12-24", str(tmp_path))
    t = _row(card, "conductor")["trade_list"][0]
    assert (t["best_prem"], t["best_pct"], t["given_back_pct"], t["best_source"]) == (68.0, 36.0, 16.0, "exit reason")
    assert "ending capital does not match the trades: −₹200 unexplained" in sc.render(card)


def test_earlier_days_are_read_quickly_with_the_same_answer(tmp_path):
    import random
    rng = random.Random(7)
    wanted = sc._EXIT_ONLY
    pieces = ['{"event": "exit", "key": "a"}', '{"event":"exit","key":"b"}', '{"event": "flat", "why": "x"}',
              '{"event": "path", "key": "a"}', '{"event": "exit", "key": }', 'garbage', '{"event": "exit"', "", "  ",
              ' {"event": "exit", "key": "c"} ', '{"event": "x", "note": "\\"event\\": \\"exit\\""}']
    p = tmp_path / "j.jsonl"
    for n in range(300):
        pool = pieces[:4] if n % 2 else pieces
        text = rng.choice(["\n", "\r\n"] if n % 5 == 0 else ["\n"]).join(rng.choice(pool) for _ in range(rng.randrange(0, 9)))
        p.write_bytes((text + rng.choice(["", "\n"])).encode())
        slow, bad = [], 0
        for line in p.read_bytes().split(b"\n"):                        # the plain reading, line by line
            line = line.strip()
            if not line:
                continue
            if not (line.startswith(b"{") and line.endswith(b"}")):
                bad += 1
            elif any(w in line for w in wanted):
                try:
                    o = json.loads(line)
                    if o.get("event") in sc._KINDS:
                        slow.append(o)
                except ValueError:
                    bad += 1
        assert sc.read_journal(str(p), full=False, wanted=wanted) == (slow, bad), text


def test_finished_days_are_read_once_and_again_when_they_change(tmp_path, monkeypatch, capsys):
    def day(d, net):
        _write(tmp_path, "conductor", d, [_entry("09:30:00", K1, "b", 100.0),
                                          _exit("09:40:00", K1, "b", 101.0, net + 300.0, 1.0, 100000.0 + net, net=net, fees=250.0)])
    for d, net in (("2026-12-23", 5000.0), ("2026-12-24", -7000.0), ("2026-12-28", 900.0)):
        day(d, net)
    read = []
    real = sc.read_journal
    monkeypatch.setattr(sc, "read_journal", lambda p, **k: read.append(os.path.basename(p)[10:20]) or real(p, **k))
    args = ["2026-12-28", "--data", str(tmp_path)]
    path = tmp_path / "conductor" / "scorecards" / "scorecard_2026-12-28.json"
    assert sc.main(args) == 0 and sorted(read) == ["2026-12-23", "2026-12-24", "2026-12-28"]
    first = path.read_bytes()
    read.clear()
    assert sc.main(args) == 0 and read == ["2026-12-28"] and path.read_bytes() == first       # only today again
    assert json.loads(first) == json.loads(json.dumps(sc.build("2026-12-28", str(tmp_path))))  # as without the file
    read.clear()
    day("2026-12-24", 12345.0)                                          # a journal that grew or was mended
    sc.main(args)
    assert sorted(read) == ["2026-12-24", "2026-12-28"]
    rec = json.loads(path.read_text(encoding="utf-8"))["record"]["rows"][0]
    assert rec["net_rs"] == 13245.0
    cache = tmp_path / "conductor" / "scorecards" / "read_days.json"
    for broken in ("{", '{"code": 1, "days": {}}', "[]"):               # unreadable, or written by other code
        cache.write_text(broken, encoding="utf-8")
        read.clear()
        assert sc.main(args) == 0 and len(read) == 3
    cache.unlink()
    sc.main(args + ["--no-save"])
    assert not cache.exists()
    capsys.readouterr()


def test_the_books_own_day_is_found_from_the_end_of_the_file(tmp_path, monkeypatch):
    rows = [{"day": f"2026-12-{d:02d}", "book": b, "trades": [{"key": K1, "pad": "x" * (d % 7) * 9}]}
            for d in range(1, 29) for b in ("a", "b", "c")]
    with open(tmp_path / "days.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r) + "\n" for r in rows)
    for tail in (50, 400, 1500, 1 << 20):
        monkeypatch.setattr(sc, "_TAIL", tail)
        for d in ("2026-12-01", "2026-12-13", "2026-12-28", "2026-12-29", "2026-11-30"):
            want = {r["book"]: r["trades"] for r in rows if r["day"] == d and r["book"] in ("a", "c")}
            assert sc.load_book_days(str(tmp_path), d, {"a", "c"}) == want, (tail, d)


def test_a_sale_repeated_after_a_kill_is_one_trade(tmp_path):
    """23 Dec review: the exit row was on disk, the books were not. The restart sells the same trade again."""
    first = _exit("09:46:28", K2, "apex_edge", 170.0, -1.0, -2.0, 99700.0, net=-300.0, fees=1.0)
    second = _exit("09:47:02", K2, "apex_edge", 170.5, -1.0, -1.8, 99681.66, net=-318.34, fees=1.0)
    p = tmp_path / "j.jsonl"
    rows = [_entry("09:33:48", K2, "apex_edge", 173.45), first, second]
    p.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    for full in (True, False):
        d = sc.account_day(str(p), "2026-12-24", full=full)
        assert (d["trades"], d["lost"], d["net_rs"], d["end_capital"], d["repeated"]) == (1, 1, -318.34, 99681.66, 1)
    assert sc.account_day(str(p), "2026-12-24")["trade_list"][0]["time_in"] == "09:33:48"
    # two real trades of the same contract stay two, also when only the exits are read
    third = _exit("10:10:00", K2, "apex_edge", 170.0, -1.0, -2.0, 99381.66, net=-300.0, fees=1.0)
    p.write_text("".join(json.dumps(r) + "\n" for r in rows[:1] + [second, _entry("10:00:00", K2, "apex_edge", 171.0), third]), encoding="utf-8")
    for full in (True, False):
        d = sc.account_day(str(p), "2026-12-24", full=full)
        assert (d["trades"], d["net_rs"], d["repeated"]) == (2, -618.34, 0)


def test_the_card_says_when_the_record_is_long_enough_to_judge(tmp_path):
    tell = sc.enough_to_tell
    assert tell([]) is None and tell([[], []]) is None
    early = tell([[20.0], [20.0, 20.0]])                       # two perfect days prove nothing
    assert early["call"] == "too early" and early["low"] is None and early["trades"] == 3 and early["mean"] == 20.0
    up, down = tell([[4.0, 6.0]] * 12), tell([[-4.0, -6.0]] * 12)
    assert up["call"] == "a profit is showing" and up["low"] > 0 and down["call"] == "a loss is showing" and down["high"] < 0
    mixed = [[20.0, -10.0], [-10.0], [-10.0, -10.0], [92.0]] + [[-10.0, 20.0], [-10.0]] * 4 + [[]]
    a = tell(mixed)
    assert a["call"] == "cannot tell yet" and a["low"] < 0 < a["high"] and a["days"] == 12 and a == tell(mixed)
    # on the card: only the record's own days, results after charges as a share of the money that was in the trade
    for d in ("2026-12-23", "2026-12-24"):
        _write(tmp_path, "conductor", d, [_entry("10:00:00", K1, "b", 100.0),
                                          _exit("10:05:00", K1, "b", 90.0, -10000.0, -10.0, 89500.0, net=-10500.0)])
    card = sc.build("2026-12-24", str(tmp_path), cache={})
    assert card["record"]["enough_to_tell"]["trades"] == 1 and card["record"]["enough_to_tell"]["mean"] == -10.5
    text = sc.render(card)
    assert "Is the live account proven? Too early." in text and "+3.5 % needs about 110 trades" in text
