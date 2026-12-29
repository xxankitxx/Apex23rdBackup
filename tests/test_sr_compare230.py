"""Read-only paired S/R ledger checks. No live feeds, engine or market tapes."""
from datetime import datetime
import json
import sys

import pytest

from apex.conductor import evolution_evidence, evolution_sr


DAY = "2026-12-29"
START = datetime(2026, 12, 29, 9, 15, tzinfo=evolution_evidence.IST).timestamp()
END = START + 6.5*3600


def journal(rank, *, idle=False, delay=0, readings=200):
    weighted = rank == "weighted"
    terms = [100000,10,20,1800,"09:25","14:45","15:00","15:40"] + (["weighted"] if weighted else [])
    account = dict(day=DAY, v=1, ranking=rank, policy=json.dumps(terms), start=100000, cash=100000,
                   fees=0, closed=0, wins=0, losses=0, signals=0, skipped=0, revision=0, pos=None)
    rows = []

    def emit(t, kind=None, **event):
        account.update(at=t, revision=account["revision"] + int(kind is not None))
        obs = dict(firstAt=START+delay, lastAt=t, publications=int(t-START-delay)+1, gapCount=0,
                   guardCount=0, restarts=0, close="15:45", publicationGaps=0, rejected=0,
                   rankReadings=readings if rows else 0, lastRankAt=START+500 if rows and readings else None)
        rows.append(dict(observer=obs, gatewayBuild="same", account=account.copy(),
                         events=[dict(kind=kind, at=t, **event)] if kind else []))

    emit(START+delay)
    if not idle:
        entry = START + (2702 if weighted else 2707)
        pos = dict(key="CE", qty=910, entry=105, lot=65, slice=1755, t_in=entry, buyFee=66.64,
                   buyQuote=entry-.1, buyDepth=entry-.1,
                   trigger=entry-2, confirmation=entry-1)
        account.update(signals=1, skipped=1)
        emit(entry-3, "skipped")
        account.update(signals=2, arm={"at":entry-2})
        emit(entry-2, "armed")
        account.update(arm=None, pending={"at":entry-1})
        emit(entry-1, "confirmed")
        account.update(pending=None, pos=pos)
        emit(entry, "bought", position=pos)
        emit(entry+1, "sell trigger")
        # Price, fees and net from independently observed JS paper-account fills.
        exit_price, fees, net = (132,320.92,24249.08) if weighted else (89,245.78,-14805.78)
        trade = dict(pos, exit=exit_price, t_out=entry+2, sellTrigger=entry+1, fees=fees, net=net,
                     sellQuote=entry+1.9, sellDepth=entry+1.9)
        account.update(pos=None, closed=1, fees=fees, cash=100000+net, wins=int(net>0), losses=int(net<0))
        emit(entry+2, "sold", trade=trade)
    account.update(ended=True)
    emit(END, "end")
    return rows


def write(base, rank, rows):
    path = base / "evidence" / ("sr-paper-"+("weighted-" if rank == "weighted" else "")+DAY+".jsonl")
    path.parent.mkdir(exist_ok=True)
    path.write_text("".join(json.dumps(row)+"\n" for row in rows), encoding="utf-8")
    return path


def test_after_charges_and_evolution_summary(tmp_path, capsys, monkeypatch):
    for rank in ("raw","weighted"):
        write(tmp_path,rank,journal(rank))
    result = evolution_sr.compare(tmp_path, DAY)
    raw, weighted = result["books"].values()
    assert result["eligible"] and result["booked_delta_rs"] == 39054.86
    assert (raw["fills"], raw["signals"], raw["skipped"], raw["closes"], raw["losses"]) == (1,2,1,1,1)
    assert (raw["gross_rs"],raw["fees_rs"],raw["drawdown_rs"]) == (-14560,245.78,14805.78)
    assert (weighted["wins"],weighted["drawdown_rs"],weighted["reported_net"]) == (1,0,24249.08)
    summary = evolution_evidence.analyze(tmp_path, DAY)
    assert summary["detail"]["sr_comparison"]["booked_delta_rs"] == 39054.86
    assert summary["detail"]["sr_weighted"]["wins"] == 1
    monkeypatch.setattr(sys,"argv",["sr", DAY,"--data",str(tmp_path)])
    assert evolution_sr.main() == 0
    text = capsys.readouterr().out
    assert "200 eligible S/R readings" in text and "+39,054.86" in text


def test_idle_is_not_missing(tmp_path):
    write(tmp_path,"raw",journal("raw",idle=True))
    partial = evolution_sr.compare(tmp_path,DAY)
    assert "weighted" not in partial["books"] and partial["booked_delta_rs"] is None
    write(tmp_path,"weighted",journal("weighted",idle=True))
    result = evolution_sr.compare(tmp_path,DAY)
    assert result["eligible"] and result["booked_delta_rs"] == 0


@pytest.mark.parametrize("problem",["no readings","late","gapCount","guardCount","restarts","rejected","publicationGaps"])
def test_shared_coverage_issue_is_provisional(tmp_path,problem):
    for rank in ("raw","weighted"):
        rows = journal(rank,idle=True,delay=6 if problem=="late" else 0,
                       readings=0 if problem=="no readings" else 200)
        if problem not in ("late","no readings"):
            rows[-1]["observer"][problem] = 1
        write(tmp_path,rank,rows)
    result = evolution_sr.compare(tmp_path,DAY)
    assert not result["eligible"] and result["issues"] and result["booked_delta_rs"] == 0
    assert "provisional" in list(evolution_sr.lines(result))[-1][1]
    if problem == "no readings":
        assert "No eligible S/R readings" in result["issues"]


@pytest.mark.parametrize("problem",["truncated","unclosed","funds","missing purchase","tag","coverage",
                                     "fees","account","revision","build","observer","policy","depth","rank count"])
def test_withhold_delta_on_bad_or_unmatched_journals(tmp_path,problem):
    write(tmp_path,"raw",journal("raw"))
    rows = journal("weighted")
    if problem == "unclosed":
        rows = rows[:-2]
    elif problem == "funds":
        for row in rows:
            row["account"]["cash"] += 1
            row["account"]["start"] += 1
            row["account"]["policy"] = row["account"]["policy"].replace("100000","100001")
    elif problem == "missing purchase":
        rows[-2]["events"][0]["trade"]["key"] = "PE"
    elif problem == "tag":
        rows[-1]["account"]["ranking"] = "raw"
    elif problem == "coverage":
        rows[-1]["observer"]["publications"] += 1
    elif problem == "fees":
        rows[-2]["events"][0]["trade"]["fees"] += .01
    elif problem == "depth":
        trade = rows[-2]["events"][0]["trade"]
        trade["sellDepth"] = trade["sellTrigger"]
    elif problem == "rank count":
        rows[-1]["observer"]["rankReadings"] = 1
    elif problem == "account":
        rows[-1]["account"]["cash"] -= .01
    elif problem == "revision":
        rows[-1]["account"]["revision"] += 1
    elif problem == "build":
        for row in rows:
            row["gatewayBuild"] = "different"
    elif problem == "observer":
        rows[-1]["observer"]["lastAt"] -= 5
    elif problem == "policy":
        for row in rows:
            row["account"]["policy"] = row["account"]["policy"].replace("09:25","09:26")
    path = write(tmp_path,"weighted",rows)
    if problem == "truncated":
        with path.open("a",encoding="utf-8") as f:
            f.write("{")
    result = evolution_sr.compare(tmp_path,DAY)
    assert result["booked_delta_rs"] is None and result["issues"] and not result["eligible"]
    if problem == "unclosed":
        b = result["books"]["weighted"]
        assert b["fills"] == 1 and b["closes"] == 0 and b["reported_net"] is None
