"""The ideas ledger: every idea for improving the account, written down once, with what would count as
success fixed before it is tested, and what happened. The nightly review reads it. Nothing here trades.

Status: "waiting"  not yet tested; ranked each night by the money its leak cost on the reviewed sessions
        "testing"  has a paper account in the running round; not read before the round ends
        "rejected" tested and failed; `doc` says where; it is not tested again unless something new is named
        "lead"     small or unproven support; being counted, not acted on
        "adopted"  in use from `since`; `watch` names the nightly figure it was meant to move

`leak` ties an idea to a figure the review measures on the live account every night (evolution._leaks):
entry_rs, exit_rs, charges_rs, losers_rs, giveback_rs, idle_min, far_buys. An idea without a measured leak is
listed after those that have one.

To add an idea: append a row with the day, who proposed it, and the measure. To close one: change its status
and write the result and the document. Never delete a row: the point is that it is not proposed again.
"""

LEDGER = [
    # --- in the running round -------------------------------------------------------------------------------------
    dict(id="R1-pp", day="2026-12-28", who="Claude", status="testing", where="Round 1 · conductor_pp",
         idea="Sell Opening range trades on Pullback's exits (+20 %, -10 %, 30 minutes)",
         measure="The six round tests against the live account"),
    dict(id="R1-p4", day="2026-12-28", who="Claude", status="testing", where="Round 1 · conductor_p4",
         idea="After the pair, also take Leader and Breakout: more trades",
         measure="The six round tests against the live account"),
    dict(id="R1-pl", day="2026-12-28", who="Claude", status="testing", where="Round 1 · conductor_pl",
         idea="No late Opening range buys",
         measure="The six round tests. Differs from live so rarely that it is unlikely to reach 8 different days."),
    dict(id="R1-pf", day="2026-12-28", who="owner", status="testing", where="Round 1 · conductor_pf",
         idea="Protect the profit: once +10 % over the rule price, sell if the whole-position bid falls to +3 %",
         measure="The six round tests. The floor is measured from the rule price, not the price paid."),
    dict(id="R1-fd", day="2026-12-28", who="Claude", status="testing", where="Round 1 · conductor_fd",
         idea="Every pool book plus three bets against the move: a different kind of account",
         measure="The six round tests against the live account"),

    # --- a shadow outside the round (it changes nothing in Round 1) ---
    dict(id="L-eve", day="2026-12-30", who="owner", status="lead", doc="docs/245",
         where="conductor_ee (no stop) and conductor_e50 (sells at half the price paid), from 31 Dec 2026",
         idea="Trade only on expiry day and the session before: the pair's first trade, sold at +10 % after charges",
         result="Recorded and older days together: 25 of 213 lost, worst day the whole stake; older years alone not proven",
         measure="About 40 such days, roughly five months. Wins on at least 8 of 10 days traded, and money after "
                 "charges above zero with the best day left out. One loss can cost the whole stake without the stop."),

    dict(id="L-climb", day="2026-12-30", who="owner", status="lead", doc="docs/246", where="conductor_cp, from 31 Dec 2026",
         idea="Climb out, then protect: the live pair's trades; day at +5 % sells at +8 %, day below zero sells once back at +1 %",
         result="Losing days 11 to 7 of 29, 6 to 4 of 18, and 263 to 238 of 468 older ones; more money is not proven",
         measure="Against the live pair to 25 Jan 2027: fewer losing days and a lower share of losing trades, "
                 "with no less money after charges."),

    dict(id="L-overnight", day="2026-12-31", who="owner", status="lead", doc="docs/248",
         where="paper record data/learning/overnight_credit.md, from 31 Dec 2026",
         idea="Overnight, capped loss: at 10:00 sell the option 50 points behind the day's move, buy 100 further, hold to expiry",
         result="52 of 135 lost on stored prices; 1 of the best 20 rules passed; no edge does as well 25 % of the time on the later trades",
         measure="Judged once at 40 settled trades: money above zero, also without the best trade, under half lost, "
                 "and more than the opposite side at the same moments. Dropped at a fall of Rs 50,000."),

    dict(id="L-expiry-room", day="2027-01-01", who="Claude", status="lead",
         where="counted nightly in data/learning/leads_1jan.md, from 4 Jan 2027",
         idea="Pullback on expiry day: sell at -20 % / +40 % in place of -10 % / +20 %",
         result="Older minute-bar estimates show 118 losses versus 128 in 197 trades. The nine-trade comparison lacks a saved price audit.",
         measure="Judged once at 30 trades: fewer losers, a better average, and still better without the trade it helped most."),
    dict(id="L-orb-vix", day="2027-01-01", who="Claude", status="lead",
         where="counted nightly in data/learning/leads_1jan.md, from 4 Jan 2027",
         idea="Opening range loses more often when India VIX is above 14.82",
         result="High VIX lost 63% and 61% in two older samples. Low VIX depended on the cutoff. The recent sample had no low-VIX comparison.",
         measure="Judged once at 30 such trades: 60 % or more lost, average below zero, also without the worst one."),

    # --- waiting, tied to a figure measured every night ----------------------------------------------------------------
    dict(id="W-entry", day="2026-12-28", who="Claude (docs/225 H-03)", status="waiting", leak="entry_rs",
         idea="Investigate expensive entries where the rule print was inside the spread",
         measure="Separate clock disagreement from a valid price comparison. Require a contemporaneous print, "
                 "quotes and size before drawing a conclusion about better fills."),
    dict(id="W-giveback", day="2026-12-28", who="Gemini", status="waiting", leak="giveback_rs",
         idea="One exit idea judged on observed full-size bid peaks, not rule prices",
         measure="Net after charges and winners of 20 %+ kept, against the same entries on the live exit."),
    dict(id="W-idle", day="2026-12-28", who="Claude (docs/225)", status="waiting", leak="idle_min",
         idea="What did other accounts earn while the live account was free? Separate eligible time from the 14:45 cutoff.",
         measure="Mean across distinct signals traded entirely inside idle intervals. Take the median of distinct "
                 "returns on capital for each signal. Skip non-participating days in the directional check."),
    dict(id="W-sr", day="2026-12-28", who="owner", status="waiting",
         idea="S/R extremes paper book, once it has a clean record of its own",
         measure="Its own settled journal over a round: net after charges, losing days, runners kept."),
    dict(id="W-gates", day="2026-12-28", who="DeepSeek", status="waiting",
         idea="Count what each gate turned away, using the trades it refused",
         measure="Winners refused against losers refused, on other accounts' real fills of the same signal."),
    dict(id="W-scores", day="2026-12-28", who="Claude (docs/225 H-08)", status="waiting",
         idea="Check each of the six scores on every saved reading, not only on trades taken",
         measure="Each reading against the same option's bid 5 and 15 minutes later; rank agreement per score "
                 "and what each adds beyond the others."),

    # --- research leads without an automated counter ---
    dict(id="L-heavy", day="2026-12-03", who="Claude", status="lead", doc="memory: tape-bench-nonprice-3dec",
         idea="Heavyweight stocks moving ahead of the index by 5 minutes", result="Held on 31 tapes; tape evidence only."),
    dict(id="L-pb-checks", day="2026-12-25", who="Claude", status="lead", doc="docs/193",
         idea="Two Pullback checks", result="Counted nightly by research/loss30/count_checks.py."),
    dict(id="L-expiry", day="2026-11-14", who="Claude", status="lead", doc="memory: expiry-regime-and-fastlab",
         idea="The edge sits near expiry", result="Recent months only; unproven."),

    # --- tested and closed: not to be proposed again ------------------------------------------------------------------------------
    dict(id="X-ladder", day="2026-12-15", who="owner", status="rejected", doc="docs/136",
         idea="Ladder trailing stop", result="Cut the paper money to Rs 9.5 lakh."),
    dict(id="X-flat10", day="2026-12-15", who="owner", status="rejected", doc="docs/143",
         idea="Sell at minute 10 if under +3 %", result="Cut the money to 0.05x; killed 6 big wins."),
    dict(id="X-rest15", day="2026-12-15", who="Claude", status="rejected", doc="docs/136",
         idea="15-minute rest on the same side after a loss", result="Hurt."),
    dict(id="X-top5", day="2026-12-15", who="owner", status="rejected", doc="memory: dynamic-top5-pool-15dec",
         idea="The day's top-5 leaders as the live pool", result="Rs 1.13 lakh against Rs 33.9 crore."),
    dict(id="X-chooser", day="2026-12-13", who="Claude", status="rejected", doc="docs/132, docs/135, docs/193",
         idea="Choosing the book by its recent record or following the leader", result="No chooser beats the fixed account on unseen days."),
    dict(id="X-greeks", day="2026-12-15", who="owner", status="rejected", doc="docs/138",
         idea="A Greek reading that separates losers before the trade", result="None does."),
    dict(id="X-oi", day="2026-12-13", who="owner", status="rejected", doc="docs/131",
         idea="OI money as an entry rule", result="Follows the index; helps none of the 257 trades."),
    dict(id="X-avwap", day="2026-12-05", who="owner", status="rejected", doc="memory: avwap-study-5dec",
         idea="AVWAP alignment to cut losers", result="Does not cut losers."),
    dict(id="X-itm", day="2026-12-05", who="owner", status="rejected", doc="memory: itm-study-5dec",
         idea="In-the-money readings with VWAP/AVWAP", result="Cut no losers; entries fail on two years of real bars."),
    dict(id="X-indicators", day="2026-12-06", who="owner", status="rejected", doc="memory: indicator-panels-6dec",
         idea="127 indicator readings and 20 setups as entry reasons", result="None beat a no-reason trade on 31 tapes."),
    dict(id="X-noise", day="2026-12-01", who="Claude", status="rejected", doc="memory: published-strategies-test-1dec",
         idea="Published noise breakout and intraday momentum", result="Fail on real prices and tape."),
    dict(id="X-exits20", day="2026-12-01", who="Claude", status="rejected", doc="docs/120",
         idea="Twenty exit rules from the winners-and-losers study", result="All fail on the earlier year."),
    dict(id="X-pause", day="2026-12-15", who="owner", status="rejected", doc="docs/144",
         idea="Pause after a profit", result="Fails."),
    dict(id="X-score", day="2026-12-24", who="owner", status="rejected", doc="docs/190, docs/130",
         idea="The entry score or stated probability as a way to pick winners", result="Picks no winners."),
    dict(id="X-vol", day="2026-12-17", who="owner", status="rejected", doc="docs/147",
         idea="Volatility rule on the live account", result="Owner's word: off."),
    dict(id="X-fc-entry", day="2026-12-23", who="Claude", status="rejected", doc="memory: forecast-lab-check-23dec",
         idea="Forecast Lab lean at entry", result="Does not help the pair."),
    dict(id="X-settings", day="2026-12-25", who="Claude", status="rejected", doc="docs/192",
         idea="About 1,300 settings on 171 shadow books", result="None beats luck."),
    dict(id="X-when-fails", day="2027-01-01", who="owner", status="rejected", doc="research/box1jan/when.txt",
         idea="A regime, volatility or Greek reading at the buy that says when Pullback fails",
         result="28 readings, 1,654 trades: the direction held on the unseen year for 14 of 28, what luck gives."),
    dict(id="X-price-check", day="2026-12-25", who="Claude", status="rejected", doc="docs/193",
         idea="A price check that stops straight losers", result="Straight losers are chance; no price check pays."),
]

LEAKS = {"entry_rs": "Buy minus in-spread print", "exit_rs": "In-spread print minus sale",
         "charges_rs": "Charges", "losers_rs": "Losing trades", "giveback_rs": "Given back from the best bid on winners",
         "idle_min": "Eligible minutes flat with no signal", "far_buys": "Buys 1 % or more above the rule price"}


def by_status(status):
    return [dict(x) for x in LEDGER if x["status"] == status]


def queue(leaks=None, days=0):
    """The night's research list: waiting ideas ranked by what their leak cost, then the leads.
    leaks: {name: total over the reviewed sessions}. Rejected ideas never appear; their count does."""
    leaks = leaks or {}
    cost = lambda x: max(0, leaks.get(x.get("leak"), 0) or 0) if x.get("leak", "").endswith("_rs") else 0
    waiting = sorted(by_status("waiting"), key=lambda x: (-cost(x), "leak" not in x, x["id"]))
    out = []
    for x in waiting:
        leak = x.get("leak")
        if leak and leaks.get(leak) is not None:
            amount = leaks[leak]
            size = (f"Rs {amount:,.0f}" if leak.endswith("_rs") else f"{amount:,.0f} min" if leak == "idle_min"
                    else f"{amount:,.0f}")
            status = f"{LEAKS[leak]} · {size} over {days} reviewed session{'s' if days != 1 else ''}"
        else:
            status = "Waiting · no nightly figure yet"
        out.append(dict(name=x["idea"], status=status, why="Proposed " + x["day"] + " · " + x["who"],
                        measure=x["measure"], id=x["id"]))
    for x in by_status("lead"):
        out.append(dict(name=x["idea"], status="Research lead · unmeasured", why=x.get("result", ""),
                        measure="See " + x.get("doc", "the ledger"), id=x["id"]))
    normal = lambda name: "".join(c for c in name.casefold() if c.isalnum())
    done = [x for x in LEDGER if x["status"] in ("adopted", "testing", "rejected")]
    ids, names = {x["id"] for x in done}, {normal(x["idea"]) for x in done}
    unique = []
    for row in out:
        if row["id"] in ids or normal(row["name"]) in names:
            continue
        ids.add(row["id"])
        names.add(normal(row["name"]))
        unique.append(row)
    return unique


def diagnostics(reviews):
    """Surface repeatable evidence questions only. No allocation, trading, or automatic promotion."""
    from statistics import fmean
    out = []
    usable = [r for r in reviews if r.get("live",{}).get("valid") and not r.get("issues")]
    if not usable:
        return out
    key = usable[-1].get("mark")
    same = [r for r in usable if r.get("mark")==key]
    if key and len(same)>=10:
        earlier, now = same[-10:-5],same[-5:]
        a,b = (fmean(r["live"]["net_rs"] for r in rows) for rows in (earlier,now))
        if b < a and b < 0:
            out.append(dict(name="Investigate deterioration under unchanged rules",
                            status=f"Mean daily net ₹{a:+,.2f} → ₹{b:+,.2f}",
                            why="The latest five reviewed sessions lost money on average and fell behind the preceding five.",
                            measure="Compare the same entry source and regime, including depth, charges and missed winners. Exploratory."))
    for kind, title, test in (
            ("Reversal","Are repeat givebacks concentrated in one entry source?",
             "Compare verified depth spans, eventual exits and 20% runners on new dates."),
            ("Loss","Are the repeated losses concentrated before the first positive full-size bid?",
             "Separate never-positive bids from missing depth. Check matched winners before proposing an entry change.")):
        dates = [r for r in same if any(c.get("kind")==kind for c in r.get("cases",()))]
        if len(dates)>=3:
            out.append(dict(name=title,status=f"Observed on {len(dates)} of {len(same)} reviewed days",
                            why="Recurring live-paper trade classification. The cause is still open.",measure=test))
    return out


def closed():
    """Rejected ideas, newest first: shown as one fold so nobody proposes them twice."""
    rows = sorted(by_status("rejected"), key=lambda x: x["day"], reverse=True)
    return [dict(name=x["idea"], result=x["result"], doc=x.get("doc", ""), day=x["day"]) for x in rows]


def followups(history):
    """history: the reviewed sessions' leak figures, oldest first, as [(day, {leak: value})].
    For each adopted idea with a `watch` figure: its average before and since adoption."""
    out = []
    for x in by_status("adopted"):
        key, since = x.get("watch"), x.get("since")
        if not key or not since:
            continue
        before = [v[key] for d, v in history if d < since and v.get(key) is not None][-20:]
        after = [v[key] for d, v in history if d >= since and v.get(key) is not None][:20]
        if before and after:
            out.append(dict(id=x["id"], idea=x["idea"], figure=LEAKS.get(key, key), since=since,
                            before=round(sum(before) / len(before), 2), after=round(sum(after) / len(after), 2),
                            days_before=len(before), days_after=len(after)))
    return out
