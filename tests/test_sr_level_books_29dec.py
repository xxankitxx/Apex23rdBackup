"""29 Dec: the nightly reader's summary of the three level-book journals. Files in tmp_path only."""
import json
import sys

from apex.conductor import evolution_sr


DAY = "2026-12-29"


def trade(t_out, net, reason, **more):
    return dict(key="NIFTY|OPT|2026-12-31|25400|CE", side="support", level=25390, strength=72, score=22.5,
                quality=.6, fut=25392, qty=910, entry=105, exit=107, fees=300.25, t_in=t_out-60,
                t_out=t_out, net=net, reason=reason, **more)


def write(tmp_path, prefix, rows):
    folder = tmp_path/"evidence"
    folder.mkdir(exist_ok=True)
    (folder/(prefix+DAY+".jsonl")).write_text("".join(
        r if isinstance(r, str) else json.dumps(r)+"\n" for r in rows), encoding="utf-8")


def account(cash, **more):
    return dict(v=1, day=DAY, start=100000, cash=cash, signals=3, skipped=1, pos=None, **more)


def test_missing_journals_are_notes_not_errors(tmp_path):
    books = evolution_sr.level_books(tmp_path, DAY)
    assert list(books) == ["level", "agree", "trap"]
    assert all(not b["available"] and b["net_rs"] is None and b["trades"] == 0 for b in books.values())
    assert [value for _, value, _ in evolution_sr.level_lines(books)] == ["Unavailable"]*3
    assert evolution_sr.level_books(tmp_path/"nowhere", "not-a-day")["trap"]["note"] == "journal unavailable"


def test_trades_wins_losses_net_and_exit_reasons(tmp_path):
    won, lost = trade(1000, 1500.5, "Net target"), trade(2000, -700.25, "Level broken")
    write(tmp_path, "sr-level-", [
        dict(account=account(100000), events=[]),
        dict(account=account(101500.5), events=[dict(kind="sold", trade=won)]),
        dict(account=account(101500.5), events=[dict(kind="sold", trade=won)]),      # the same line twice
        "{torn\n",
        dict(account=account(100800.25, ended=True), events=[dict(kind="sold", trade=lost), dict(kind="end")]),
    ])
    write(tmp_path, "sr-agree-", [dict(account=account(100000, ended=True), events=[])])
    write(tmp_path, "sr-trap-", ["[]\n", "{}\n", '{"account":7,"events":5}\n'])
    books = evolution_sr.level_books(tmp_path, DAY)
    level = books["level"]
    assert (level["trades"], level["wins"], level["losses"], level["net_rs"], level["fees_rs"]) == (2, 1, 1, 800.25, 600.5)
    assert level["reasons"] == {"Net target": 1, "Level broken": 1}
    assert level["ended"] and not level["open"] and "1 damaged line skipped" in level["note"]
    assert "do not add up" not in level["note"]
    assert (books["agree"]["available"], books["agree"]["trades"], books["agree"]["net_rs"]) == (True, 0, 0)
    assert not books["trap"]["available"]
    lines = list(evolution_sr.level_lines(books))
    assert lines[0][1] == "₹+800.25 booked after charges" and "1 Level broken, 1 Net target" in lines[0][2]
    assert lines[2][1] == "Unavailable"


def test_main_prints_the_level_books_and_keeps_its_exit_code(tmp_path, capsys, monkeypatch):
    write(tmp_path, "sr-level-", [dict(account=account(101500.5, ended=True),
                                      events=[dict(kind="sold", trade=trade(1000, 1500.5, "Net target"))])])
    monkeypatch.setattr(sys, "argv", ["sr", DAY, "--data", str(tmp_path)])
    assert evolution_sr.main() == 1          # the pair's journals are absent: its own verdict is unchanged
    text = capsys.readouterr().out
    assert "Buy at the level · ₹+1,500.50 booked after charges" in text and "Failed break · Unavailable" in text
    monkeypatch.setattr(sys, "argv", ["sr", DAY, "--data", str(tmp_path), "--json"])
    evolution_sr.main()
    assert json.loads(capsys.readouterr().out)["level_books"]["level"]["wins"] == 1
