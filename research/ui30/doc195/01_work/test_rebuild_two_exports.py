"""Proof of rebuild_two_exports.py: (1) it reproduces six exports the engine did write, byte for byte; (2) the two rebuilt days agree with the
engine's own event log on every sale time, result and closing capital; (3) 9 November also agrees with the account's own journal."""
import csv,io,json,re
import rebuild_two_exports as R

KNOWN={"2026-10-30":"c20_9x","2026-11-03":"c20_9x","2026-11-05":"c20_9x","2026-11-06":"c20_9x","2026-11-11":"conductor","2026-11-12":"conductor"}


def test_known_days_byte_for_byte():
    for day,book in KNOWN.items():
        want=open(R.PAPER+f"trades_{day}.csv","rb").read()
        assert R.text(day,book,R.columns(day)).encode("utf-8")==want,day


def sales(day):
    out=[]
    for line in open(R.PAPER+f"events_{day}.jsonl",encoding="utf-8"):
        j=json.loads(line)
        if j["k"]=="EXIT":
            x=j["x"]; n=lambda p: int(re.search(p,x).group(1).replace(",",""))
            out.append((j["t"],n(r"\u20b9([+\-][\d,]+)"),n(r"capital \D*([\d,]+)")))
    return out


def test_missing_days_against_event_log():
    for day,(book,like) in R.MISSING.items():
        named=[json.loads(l)["x"] for l in open(R.PAPER+f"events_{day}.jsonl",encoding="utf-8") if '"SYSTEM"' in l and "champion" in l]
        assert named and all(f"champion {book} " in x for x in named),named
        rows=list(csv.DictReader(io.StringIO(R.text(day,book,R.columns(like))))); ev=sales(day)
        assert [r["time_out"] for r in rows]==[e[0] for e in ev]
        assert all(abs(float(r["pnl_rs"])-e[1])<=1 and abs(float(r["capital_after"])-e[2])<=1 for r,e in zip(rows,ev))


def test_9_november_against_the_accounts_journal():
    book,like=R.MISSING["2026-11-09"]; rows=list(csv.DictReader(io.StringIO(R.text("2026-11-09",book,R.columns(like)))))
    j=[json.loads(l) for l in open(R.PAPER+"conductor_2026-11-09.jsonl",encoding="utf-8")]
    ex=[x for x in j if x["event"]=="exit"]; en=[x for x in j if x["event"]=="entry"]
    assert [(r["time_in"],float(r["entry"]),int(r["lots"])) for r in rows]==[(x["time"],x["entry"],x["lots"]) for x in en]
    assert [(r["time_out"],float(r["exit"]),float(r["pnl_rs"]),float(r["capital_after"])) for r in rows]==[(x["time"],x["exit"],x["pnl_rs"],x["capital"]) for x in ex]


if __name__=="__main__":
    for f in (test_known_days_byte_for_byte,test_missing_days_against_event_log,test_9_november_against_the_accounts_journal): f(); print("passed",f.__name__)
