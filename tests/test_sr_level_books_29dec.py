"""Level journal reconciliation. Generated observer checkpoints in tmp_path only."""
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from apex.conductor import evolution_evidence, evolution_sr


DAY = "2026-12-30"
START = datetime.fromisoformat(f"{DAY}T09:15:00+05:30").timestamp()
END = START + 6.5*3600
T = START + 2700


def write(tmp_path, mode, rows, day=DAY):
    folder = tmp_path/"evidence"
    folder.mkdir(exist_ok=True)
    path = folder/f"sr-{mode}-{day}.jsonl"
    path.write_text("".join(r if isinstance(r, str) else json.dumps(r)+"\n" for r in rows), encoding="utf-8")
    return path


def journal(idle=False):
    """A whole-lot purchase, net stop, later fill and close. Independent fixed JS amounts."""
    policy = ["level", 100000, 10, 20, 1800, "09:25", "14:45", "15:00", "15:40", 60, 3, 7.5, 6, 300, 15, .4, 10]
    x = dict(v=1, book="srLevel", name="Buy at the level", policy=json.dumps(policy), day=DAY, start=100000,
             cash=100000, signals=0, skipped=0, closed=0, wins=0, losses=0, fees=0, revision=0,
             warning="", pending=None, pos=None, trades=[], prior=dict(net=0, fees=0, wins=0, losses=0))
    rows = []

    def emit(at, kind=None, **event):
        x.update(at=at, revision=x["revision"] + int(kind is not None))
        obs = dict(firstAt=START, lastAt=at, publications=int(at-START)+1, gapCount=0, guardCount=0, restarts=0,
                   close="15:45", publicationGaps=0, rejected=0, rankReadings=500 if rows else 0,
                   lastRankAt=T if rows else None)
        rows.append(deepcopy(dict(observer=obs, gatewayBuild="abcd1234", account=x,
                                  events=[dict(kind=kind, at=at, **event)] if kind else [])))

    emit(START)
    if not idle:
        leg = dict(key="NIFTY|OPT|2026-12-31|25400|CE", expiry="2026-12-31", strike=25400, rr="CE",
                   side="support", level=25390, strength=72, score=22.5, quality=.6, fut=25392, line=25384)
        why = "Futures came down to support"
        x.update(signals=1, pending=dict(leg, at=T, action="buy", reason=why))
        emit(T, "signal", **leg, action="buy", reason=why)
        point = dict(at=T, value=22.5, quality=.6, fut=25392)
        rows[-1]["srHistory"] = dict(day=DAY, mode="live", expiry=leg["expiry"], last=T, rows=[point])
        pos = dict(leg, qty=910, lot=65, slice=1755, entry=105, t_in=T+1, buyFee=66.64, trigger=T,
                   buyQuote=T+.9, buyDepth=T+.9, why=why, net=None, peak=None, trough=None, bid=None, markAt=None)
        x.update(pending=None, pos=pos)
        emit(T+1, "bought", position=pos)
        x["pending"] = dict(leg, action="sell", at=T+2, reason="Net stop")
        emit(T+2, "sell trigger", **leg, action="sell", reason="Net stop")
        sale = dict(pos, t_out=T+3, sellTrigger=T+2, sellQuote=T+2.9, sellDepth=T+2.9, exit=89, reason="Net stop",
                    fees=245.78, net=-14805.78)
        x.update(pos=None, pending=None, closed=1, cash=85194.22, losses=1, fees=245.78, trades=[sale])
        emit(T+3, "sold", trade=sale)
    x.update(ended=True)
    emit(END, "end")
    return rows


def test_missing_or_damaged_is_not_an_idle_day(tmp_path):
    books = evolution_sr.level_books(tmp_path, DAY)
    assert list(books) == ["level", "agree", "trap"]
    assert all(not b["available"] and b["net_rs"] is None and not b["settled"] for b in books.values())
    assert [value for _, value, _ in evolution_sr.level_lines(books)] == ["Unavailable"]*3
    assert not evolution_sr.level_books(tmp_path, "not-a-day")["trap"]["available"]
    write(tmp_path, "level", journal(idle=True))
    write(tmp_path, "agree", ["[]\n", "{}\n", '{"account":7,"events":5}\n'])
    write(tmp_path, "trap", [dict(account=dict(day=DAY, cash=100000, start=100000, ended=True),
                                 events=[dict(kind="sold", trade=dict(t_out=1234, net=100))])])
    books = evolution_sr.level_books(tmp_path, DAY)
    assert books["level"]["settled"] and books["level"]["net_rs"] == 0 and books["level"]["trades"] == 0
    for name in ("agree", "trap"):
        assert not books[name]["available"] and books[name]["net_rs"] is books[name]["fees_rs"] is None


def test_reconciled_amounts_nightly_evidence_and_cli(tmp_path, capsys, monkeypatch):
    write(tmp_path, "level", journal())
    result = evolution_evidence.analyze(tmp_path, DAY)
    level = result["detail"]["sr_level_books"]["level"]
    assert level["settled"] and level["ended"] and not level["open"]
    assert (level["trades"], level["losses"], level["wins"], level["reasons"]) == (1, 1, 0, {"Net stop": 1})
    assert (level["gross_rs"], level["fees_rs"], level["net_rs"], level["drawdown_rs"]) == (
        -14560, 245.78, -14805.78, 14805.78)
    assert result["detail"]["sr_comparison"]["booked_delta_rs"] is None
    metrics = [m for m in result["metrics"] if m["label"].startswith("S/R levels · ")]
    assert len(metrics) == 3 and "1 lost · 0 won" in metrics[0]["note"] and "1 Net stop" in metrics[0]["note"]
    assert any("S/R levels" in h for h in result["highlights"])
    assert "sr_level_books" not in evolution_evidence.analyze(tmp_path, "2026-12-29")["detail"]
    monkeypatch.setattr(sys, "argv", ["sr", DAY, "--data", str(tmp_path)])
    assert evolution_sr.main() == 1  # Pair absent. Its own verdict remains unchanged.
    text = capsys.readouterr().out
    assert "Buy at the level · ₹-14,805.78 booked after charges" in text and "Failed break · Unavailable" in text
    monkeypatch.setattr(sys, "argv", [*sys.argv, "--json"])
    assert evolution_sr.main() == 1
    assert json.loads(capsys.readouterr().out)["level_books"]["level"] == level


def assert_withheld(tmp_path, rows):
    write(tmp_path, "level", rows)
    b = evolution_sr.level_books(tmp_path, DAY)["level"]
    assert not b["available"] and not b["settled"] and not b["rows"]
    assert b["net_rs"] is b["observed_sold_rs"] is b["fees_rs"] is None


@pytest.mark.parametrize("record,field,value", [
    ("account", "day", "2026-12-29"), ("account", "book", "srAgree"), ("account", "name", "Failed break"),
    ("account", "disabled", True), ("account", "revision", 4), ("account", "ended", False),
    ("account", "cash", 85194.23), ("account", "fees", 245.77), ("account", "skipped", 1),
    ("account", "signals", True), ("account", "wins", 1), ("prior", "fees", 1), ("rolling", "net", 1),
    ("checkpoint", "gatewayBuild", "deadbeef"), ("observer", "lastAt", END-1), ("observer", "rankReadings", 499),
    ("signal", "side", "resistance"), ("signal", "key", "other"), ("history", "last", T-1),
    ("buy", "trigger", T-6), ("buy", "buyDepth", T), ("buy", "buyQuote", T+2), ("buy", "qty", 911),
    ("buy", "buyFee", 66.63), ("held", "entry", 106), ("request", "key", "other"),
    ("sale", "at", T+3.01), ("trade", "sellQuote", T+2), ("trade", "sellDepth", T+3.1),
    ("trade", "exit", 93), ("trade", "fees", 245.77), ("trade", "net", -14805.77), ("trade", "qty", 975),
    ("trade", "key", "other"), ("trade", "sellTrigger", T+1.9), ("trade", "reason", "Level broken"),
    ("trade", "net", float("nan")),
])
def test_conflicting_checkpoints_or_invalid_fills_withhold_the_whole_book(tmp_path, record, field, value):
    rows = journal()
    _, signal, buy, trigger, sale, end = rows
    x = end["account"]
    targets = dict(account=x, prior=x["prior"], rolling=x["trades"][0], checkpoint=trigger, observer=end["observer"],
                   signal=signal["events"][0], history=signal["srHistory"], buy=buy["events"][0]["position"],
                   held=trigger["account"]["pos"], request=trigger["events"][0], sale=sale["events"][0],
                   trade=sale["events"][0]["trade"])
    targets[record][field] = value
    # Match the snapshot to the bad event so its copy alone cannot prove the fill.
    if record == "buy":
        buy["account"]["pos"][field] = value
        rows = rows[:3]
    elif record == "trade":
        sale["account"]["trades"][0][field] = x["trades"][0][field] = value
    elif record == "signal":
        signal["account"]["pending"][field] = value
        rows = rows[:2]
    assert_withheld(tmp_path, rows)


@pytest.mark.parametrize("problem", ["wrong policy", "duplicate", "lost row", "torn", "no newline", "other session",
                                     "funding", "after end", "orphan sale"])
def test_corrupt_or_unfunded_journals_are_unavailable(tmp_path, problem):
    rows = journal()
    first, _, _, trigger, sale, end = rows
    if problem == "wrong policy":
        for r in rows:
            r["account"]["policy"] = r["account"]["policy"].replace("level", "trap")
    elif problem == "duplicate":
        rows.insert(4, sale)
    elif problem == "lost row":
        rows.remove(trigger)
    elif problem == "torn":
        rows.insert(4, "{torn\n")
    elif problem == "no newline":
        rows[-1] = json.dumps(end)
    elif problem == "other session":
        end["account"]["at"] = end["observer"]["lastAt"] = end["events"][0]["at"] = END+86400
    elif problem == "funding":
        rows = rows[:3]
        for r in rows:
            a = r["account"]
            a.update(start=95550, cash=95550, policy=a["policy"].replace("100000", "95550"))
    elif problem == "after end":
        rows.append(end)
    elif problem == "orphan sale":
        rows = [first, sale, end]
        sale["account"]["revision"] = 1
        end["account"]["revision"] = 2
    assert_withheld(tmp_path, rows)


@pytest.mark.parametrize("problem", ["gapCount", "publicationGaps", "guardCount", "restarts", "rejected",
                                     "warning", "late", "early close", "no end"])
def test_only_sales_are_provisional_when_coverage_is_partial(tmp_path, problem):
    rows = journal()
    if problem == "warning":
        rows[2]["account"]["warning"] = "Observation gap while holding"
    elif problem == "late":
        for r in rows:
            r["observer"]["firstAt"] += 6
        rows[0]["observer"]["lastAt"] = rows[0]["account"]["at"] = START+6
    elif problem == "early close":
        r = rows[-1]
        r["observer"]["lastAt"] = r["account"]["at"] = r["events"][0]["at"] = END-60
    elif problem == "no end":
        rows.pop()
    else:
        rows[-1]["observer"][problem] = 1
    write(tmp_path, "level", rows)
    books = evolution_sr.level_books(tmp_path, DAY)
    b = books["level"]
    assert b["available"] and not b["settled"] and b["net_rs"] is b["reported_net"] is None
    assert b["observed_sold_rs"] == -14805.78 and b["warnings"]
    assert "provisional" in next(evolution_sr.level_lines(books))[1]


@pytest.mark.parametrize("length,pending,opened", [(1, None, False), (2, "buy", False), (3, None, True), (4, "sell", True)])
def test_pending_or_open_is_never_a_zero_result(tmp_path, length, pending, opened):
    write(tmp_path, "level", journal()[:length])
    books = evolution_sr.level_books(tmp_path, DAY)
    b = books["level"]
    assert b["available"] and not b["settled"] and b["open"] is opened and b["pending"] == pending
    assert b["net_rs"] is b["observed_sold_rs"] is b["fees_rs"] is None
    assert next(evolution_sr.level_lines(books))[1] == "Result withheld"


def test_market_counts_are_optional_and_cannot_change_money(tmp_path):
    rows = journal()
    write(tmp_path, "level", rows)
    books, market = evolution_sr.level_report(tmp_path, DAY)
    assert market is None
    rows[-1]["account"]["market"] = dict(since=START, episodes=3, gaps=0, counts={"touch": 99})
    write(tmp_path, "level", rows)
    after, market = evolution_sr.level_report(tmp_path, DAY)
    assert after == books and not market["available"]


@pytest.mark.parametrize("readings,publications", [(0, 23401), (1, 2)])
def test_no_usable_readings_or_two_isolated_receipts_cannot_prove_a_quiet_day(tmp_path, readings, publications):
    rows = journal(idle=True)
    rows[-1]["observer"].update(publications=publications, rankReadings=readings, lastRankAt=T if readings else None)
    write(tmp_path, "level", rows)
    b = evolution_sr.level_books(tmp_path, DAY)["level"]
    assert b["available"] and b["ended"] and not b["settled"] and b["warnings"]
    assert b["net_rs"] is b["observed_sold_rs"] is None


@pytest.mark.parametrize("rank", ["expansion", "continuation", "protection", "unknown"])
def test_non_pair_rank_requires_own_policy_and_observer(tmp_path, rank):
    rows = journal(idle=True)
    for r in rows:
        x = r["account"]
        x.update(ranking=rank, policy=json.dumps(json.loads(x["policy"])[1:9]+[rank]))
    if rank == "unknown":
        with pytest.raises(ValueError, match="unknown paper book"):
            evolution_sr._read(write(tmp_path, rank, rows), DAY, rank)
        return
    assert evolution_sr._read(write(tmp_path, rank, rows), DAY, rank)["settled"]
    for r in rows:
        r["account"]["policy"] = r["account"]["policy"].replace(rank, "weighted")
    with pytest.raises(ValueError, match="policy tag mismatch"):
        evolution_sr._read(write(tmp_path, rank, rows), DAY, rank)


@pytest.mark.skipif(not shutil.which("node"), reason="needs the observer Node runtime")
def test_actual_observer_journals_rollover_restart_and_unresolved_exit(tmp_path):
    """Only synthetic publications. Exercise the real account, quote, fee and disk writers."""
    disk = tmp_path/"evidence"
    disk.mkdir()
    run = subprocess.run(["node", "-e", """
        const {rig,day,base}=require('./tests/observer187.cjs');
        const env={APEX_SR_PAPER:JSON.stringify({start:100000,stop:10,target:20,hold:1800,
          entry:'09:25',zeroEnd:'14:45',zeroFlat:'15:00',flat:'15:40'})};
        const structure=s=>{
          const value=s.testScore, quality=.6;
          const row={id:'structure',budget:15,value,quality,points:15*quality*value/100,
            reactions:{FUT:{support:{level:25000,strength:70,count:2}}}};
          return {side:'CE',at:s.published_s,rows:[null,null,null,null,row]};
        };
        const r=rig({env,disk:process.argv[1],structure});
        let n=0;
        function send(i,fut,bid=104,testScore=30,close=false){
          const t=base+i, ask=bid+1, qty=4000, expiry='2026-12-24';
          const depth={stamp:t-.1,received:t-.1,bids:[[bid,qty]],asks:[[ask,qty]]};
          const anchors={day,expiry,generation:0,made:t-.05,context:{depth:{'25000|CE':depth}}};
          r.pipe.emit('line','anchors\\t'+JSON.stringify({day,made:t-.05,anchors}));
          r.send(n+=2,i,{testScore,phase:close?'CLOSED':'CTS',feed:close?'DONE':'LIVE',
            w0:expiry,lot_size:65,slice_limit:1755,fut_ltp:fut,fut_age:.1,fut_trade_stamp_s:t-.1,
            fut_trade_age_s:.1,spot:24980,spot_range:{age:.1},book:{capital_exact:100000},
            heroes:[{strike:25000,rr:'CE',id:2,bid,ask,bqty:qty,aqty:qty,age_s:.1,
                     depth_age_s:.1,depth_bid:bid,depth_bqty:qty}]});
        }
        try{
          send(-2700,25010);
          send(0,25010);
          send(1,25010);
          send(2,25002);             // Cancel unfilled buys at the old checkpoint on restart.
          r.start();
          send(3,25010);
          for(let i=0;i<11;i++){
            const j=4+5*i, bid=i%2?132:89;
            send(j,25010);
            send(j+1,25002,104,i?-30:30);
            send(j+2,25002);
            if(!i)r.start();         // Recover both held accounts.
            send(j+3,25002,bid);
            send(j+4,25002,bid);
          }
          send(59,25004);send(60,24993);send(61,25001);send(62,25001);
          send(63,24990);            // Trap sell request remains open through close.
          send(20700,25001,104,30,true);
          const p=r.read();
          process.stdout.write(JSON.stringify({day,level:p.srLevel,agree:p.srAgree,trap:p.srTrap}));
        }finally{r.stop();}
    """, str(disk)], cwd=Path(__file__).resolve().parents[1], timeout=10, check=True,
                         capture_output=True, encoding="utf-8")
    receipt = json.loads(run.stdout)
    day = receipt["day"]
    books, market = evolution_sr.level_report(tmp_path, day)
    assert market["available"] and market["counts"] == receipt["trap"]["market"]["counts"]
    assert market["episodes"] == receipt["level"]["market"]["episodes"]
    assert market["counts"]["failedBreak"] == 1 and market["absorption"] == "unverified"
    assert books["level"]["trades"] == 11
    assert books["level"]["reasons"] == {"Net target": 5, "Net stop": 6}
    assert books["agree"]["trades"] == 1 and books["agree"]["skipped"] == 11
    for name in ("level", "agree"):
        b = books[name]
        assert not b["settled"] and b["ended"] and "restarts" in b["note"]
        assert b["observed_sold_rs"] == round(receipt[name]["cash"]-100000, 2)
        assert b["fees_rs"] == receipt[name]["fees"]
        assert b["rows"][-10:][::-1] == receipt[name]["trades"]
    trap = books["trap"]
    assert trap["open"] and trap["ended"] and not trap["settled"] and trap["pending"] == "sell"
    assert trap["observed_sold_rs"] is trap["net_rs"] is None
    # A corrupt third file cannot invalidate the other two or change the pair.
    pair = evolution_sr.compare(tmp_path, day)
    with (disk/f"sr-trap-{day}.jsonl").open("ab") as f:
        f.write(b"{torn")
    after = evolution_evidence.analyze(tmp_path, day)["detail"]
    assert after["sr_level_books"]["level"] == books["level"]
    assert after["sr_level_books"]["agree"] == books["agree"]
    assert not after["sr_level_books"]["trap"]["available"]
    assert after["sr_comparison"]["booked_delta_rs"] == pair["booked_delta_rs"]
    assert after["sr_level_market"] == market
    # A mismatched copy is never silently selected or added to another account.
    rows = [json.loads(line) for line in (disk/f"sr-agree-{day}.jsonl").read_text(encoding="utf-8").splitlines()]
    rows[-1]["account"]["market"]["gaps"] += 1
    write(tmp_path, "agree", rows, day)
    after = evolution_evidence.analyze(tmp_path, day)
    assert not after["detail"]["sr_level_market"]["available"]
    assert after["detail"]["sr_level_books"]["agree"] == books["agree"]
    assert any("disagree" in issue for issue in after["issues"])
