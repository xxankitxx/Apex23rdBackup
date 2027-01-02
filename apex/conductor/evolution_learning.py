"""After-close decisions from independent, prospective worker receipts.

Never evaluate a market state here. The fixed-grid studies are economics
probes, not a portfolio. Only the four reconciled portfolios can qualify.
"""
from collections import defaultdict
from datetime import date, datetime, timedelta
from hashlib import sha256
import ast
from math import isclose
from pathlib import Path
import re
from statistics import fmean

from . import challenge254 as trial, evolution_round as cycle
from . import evolution_model257 as model257
from .evolution_evidence import IST, _rows, _number
from .evolution_shadow import PROFILES
from .evolution_sr import _fees, _booked, _checked as check, _paise, _time
from .evolution_studies import _buy
from .opportunity234 import _fresh, _pos, _units

FAMILIES = dict(failedHigh="Failed breakout", failedLow="Failed breakdown",
                cover="Possible writer covering", reversal="S/R reversal",
                vacuum="Offer depletion with traded volume", heavy="Heavyweight acceleration",
                premium="Premium expansion", avwap="AVWAP confirmation after rejection",
                divergence="Bank Nifty divergence", trend="Momentum continuation")
REGIMES = dict(up="Rising", down="Falling", range="Two-way", quiet="Quiet", unknown="Incomplete inputs")
BOOKS = ("apex_edge", "spot_orb45", "srPaper", "srPaperWeighted", "srLevel", "srAgree", "srTrap",
         "labExpansion", "labContinuation", "labProtection")
MENU = dict(protect="Protect a fading gain", confirm="Require positive order flow and breadth",
            structure="Require structural support and breadth", anchor="Require anchor confirmation and buying flow",
            premium="Require aggressive buying and a tight spread")
_ORDERS = {
    "apex_edge": ("protect","anchor","confirm","structure","premium"),
    "spot_orb45": ("protect","premium","structure","confirm","anchor"),
    "srPaper": ("protect","confirm","anchor","premium","structure"),
    "srPaperWeighted": ("protect","structure","confirm","anchor","premium"),
    "srLevel": ("protect","anchor","structure","premium","confirm"),
    "srAgree": ("protect","premium","confirm","structure","anchor"),
    "srTrap": ("protect","confirm","structure","premium","anchor"),
    "labExpansion": ("protect","structure","premium","confirm","anchor"),
    "labContinuation": ("protect","confirm","premium","anchor","structure"),
    "labProtection": ("protect","premium","anchor","confirm","structure"),
}
EMPTY = dict(cells={}, variants={})
TARGETS = model257.TARGETS


def method_id():
    """Reconstruct the observer's normalized score, study and comparison versions."""
    static = Path(__file__).resolve().parents[1]/"static"
    def version(names, seed="", prefix="", *, worker=False):
        h = sha256(seed.encode())
        for name in names:
            source = (static / (prefix+name+".js")).read_bytes().replace(b"\r\n",b"\n")
            h.update(name.encode()+b"\0"+source+b"\0")
        if worker:
            recorder = (static.parent/"session_evidence.cjs").read_bytes().replace(b"\r\n", b"\n")
            h.update(b"session_evidence.cjs\0"+recorder+b"\0")
        return h.hexdigest()
    score = version(("levels","stocks","flows","model","research"), prefix="insight-")[:24]
    study = version(("entry253","exit253","studies253"), score)[:24]
    return version(("accounts254","learning254","sr-paper","sr-level-books","premium-lab",
                    "discovery234","forward234","execution234"), study, worker=True)


def _settings():
    from apex import config
    return dict(start=config.START_CAPITAL, stop=config.EDGE_STOP_PCT, target=config.EDGE_TGT_PCT,
                hold=config.EDGE_MAX_HOLD_S, entry="%02d:%02d" % config.SUPPRESS_UNTIL,
                zeroEnd="%02d:%02d" % config.ZERO_DTE_NO_ENTRY,
                zeroFlat="%02d:%02d" % config.ZERO_DTE_FLATTEN, flat="%02d:%02d" % config.FLATTEN_AT)


def _matches(a, b):
    return _number(a) and _number(b) and isclose(a, b, abs_tol=1e-7, rel_tol=0)


def _stratum(d):
    return d["rr"]+"/"+("expiry" if d["expiry"] == d["day"] else "regular")


def _mark(d, buy, x):
    due = buy["fill"] + x["grid"]*5
    check(due < x["t"] <= due+3)
    _fresh(x["t"], due, x["quote"], x["depth"])
    check(_matches(x["price"], trial._sweep(x["bids"], buy["qty"], False)))
    fee = _booked(_fees(buy["qty"], x["price"], False, d["slice"]))
    check(_paise(x["fee"]) == fee and
          _paise(x["net"]) == _booked(buy["qty"]*x["price"] - fee/100 - buy["debit"]))
    return x["net"]


def _observation(d, buy, end):
    """Reprice every mark, including depth and both leg charges, before training."""
    data = dict(f=d["family"], r=d["regime"], day=d["day"], funded=bool(buy),
                uid=f"{d['signal']}/{d['key']}", key=d["key"], origin=d["book"], later={},
                stratum=_stratum(d), x=model257.features(d),
                net=None, ret=None, marks=0, cheaper=None, complete=False, paired=d.get("sourceAt"))
    if not buy:
        check(not end["marks"] and end["reason"] != "complete")
        return data
    _buy(d, buy)
    size, qty, cost = d["slice"], buy["qty"], buy["debit"]
    values, offers = {}, []
    for x in end["marks"]:
        k, t = x["grid"], x["t"]
        check(_units(k) and max(values, default=0) < k <= 36 and t <= end["at"])
        values[k] = _mark(d,buy,x)
        if offer := x["offer"]:
            check(k <= 3 and _matches(offer["price"], trial._sweep(offer["asks"], qty, True)))
            debit = _booked(offer["price"]*qty + _booked(_fees(qty, offer["price"], True, size))/100)
            offers.append(debit < _paise(cost))
    check(end["reason"] != "complete" or end["at"] > buy["fill"]+180)
    data.update(marks=len(values), net=values.get(36), minute=values.get(12),
                cheaper=any(offers) if len(offers) == 3 else None)
    if 36 in values:
        data["ret"] = round(100*values[36]/cost, 6)
        cell = d.get("forecast") or {}
        if cell.get("win") is not None:
            data["brier"] = (cell["win"] - int(values[36] > 0))**2
            data["error"] = abs(cell["mean"]-data["ret"])
    p = [v*100/cost for v in values.values()]
    if p:
        data.update(high=max(p),low=min(p))
    if len(values) == 36:
        data.update(complete=True, still=max(map(abs, p)) < 2,
                    move=next((5*(i+1) for i, u in enumerate(p) if u >= 5), None))
    return data


def _expected(plan, d):
    cells = plan["cells"]
    group = d["family"]+"/"+d["regime"]
    return cells.get(group+"/"+_stratum(d), cells.get(group, cells.get(d["family"])))


def _passes(mode, a):
    def positive(name):
        return _number(a.get(name)) and a[name]>0
    if mode == "protect":
        return True
    if mode == "confirm":
        return positive("flow") and positive("stocks")
    if mode == "structure":
        return positive("structure") and positive("stocks")
    if mode == "anchor":
        return a.get("confirmed") is True and positive("flow")
    check(mode == "premium")
    return positive("aggression") and positive("bid") and positive("ask") and a["bid"]>=.99*a["ask"]


def _branch(day, end, settings, rows, selected, plan, intervals):
    result = {}
    by_book = defaultdict(list)
    for r in rows:
        by_book[r["book"]].append(r)
    check(set(end["branches"]) == set(selected))
    for name, offers in selected.items():
        check(name in BOOKS)
        mode = plan["variants"].get(name, "protect")
        x = end["branches"][name]
        check(x["at"] == end["at"] and x["day"] == day and set(x["books"]) == {name+"_base", name+"_test"})
        pair = {}
        for v in ("base", "test"):
            key = name+"_"+v
            signals = [dict(d, eligible=True) for d in offers if v == "base" or _passes(mode,d["features"])]
            pair[v] = trial.validate_branch(by_book.pop(key, []), dict(x, books={key:x["books"][key]}),
                                            settings, signals, protected=mode == "protect" and v == "test",
                                            interruptions=intervals)
        result[name] = dict(mode=mode, **pair)
    check(not by_book)
    return result


def read(path, day):
    from apex import config
    header = end = None
    previous = 0
    intervals, completed, cooled = [], {}, {}
    resumptions, interrupted, unknown_orders, outstanding = [], set(), set(), set()
    before_restart = set()
    ideas, bought, finished, obs = {}, {}, set(), []
    main, extra, lead, variants = [], [], [], []
    branches, idle = defaultdict(list), defaultdict(list)
    for i, r in enumerate(_rows(path, limit=48, maximum=50000, require_newline=True), 1):
        t, kind = r["at"], r["kind"]
        check(not end and r["v"] == 1 and r["day"] == day and r["seq"] == i and
              _pos(t) and t >= previous and datetime.fromtimestamp(t, IST).date().isoformat() == day)
        prior, previous = previous, t
        if i == 1:
            check(kind == "start" and re.fullmatch("[0-9a-f]{64}", r["method"]) and r["method"] == method_id() and
                  r["settings"] == _settings() and
                  r["close"] in ("%02d:%02d" % config.MARKET_CLOSE,"%02d:%02d" % config.EXPIRY_CLOSE) and
                  _paise(r["settings"]["start"]) == 10_000_000)
            header, plan = r, r["plan"]
            check(plan == EMPTY or plan["method"] == r["method"] and
                  plan["asOf"] <= r["prior"] < day <= plan["until"])
            continue
        if interrupted:
            check(kind == "path" and r["id"] in interrupted and r["at"] == resumptions[-1]["at"])
        elif unknown_orders:
            check(kind in ("account_fault","account_miss") and r["at"] == resumptions[-1]["at"]
                  and r.get("outcome") == "unknown" and (r["book"],r["id"]) in unknown_orders)
            unknown_orders.remove((r["book"],r["id"]))
        if kind == "resumed":
            interrupted = set(ideas) - finished
            before_restart.update(ideas)
            unknown_orders = outstanding.copy()
            check(prior == r["checkpoint"] <= r["previous"] < t and
                  isclose(r["seconds"], t-r["previous"], rel_tol=0, abs_tol=1e-6) and
                  r["unknown"] == len(interrupted) and r["unknownAccounts"] == len(unknown_orders)
                  and type(r["unfinishedHorizons"]) is int and 0 <= r["unfinishedHorizons"] <= 48)
            intervals.append((r["previous"],t))
            resumptions.append({k:r[k] for k in ("previous","at","checkpoint","seconds","unknown",
                                                 "unknownAccounts","unfinishedHorizons")})
        elif kind == "break":
            check(header["at"] <= r["previous"] < t and (not intervals or intervals[-1][1]<=r["previous"]))
            intervals.append((r["previous"],t))
        elif kind == "idea":
            ident = r["id"]
            check(ident not in ideas and r["signal"] == t and r["rr"] in ("CE","PE") and
                  r["expiry"] >= day and _units(r["strike"]) and r["strike"] % 50 == 0 and
                  r["key"] == f'NIFTY|OPT|{r["expiry"]}|{r["strike"]}|{r["rr"]}' and
                  r["lot"] == config.LOT_SIZE and r["slice"] == config.freeze_qty(day)
                  and r["cash"] == header["settings"]["start"] and
                  r["regime"] in REGIMES and r.get("forecast") == _expected(plan, r) and type(r["eligible"]) is bool)
            ideas[ident] = r
            if r["book"] == "lead":
                check(r["family"] in BOOKS[:2] and not r["eligible"] and
                      (not r["branch"] or r["timely"]) and (not r["assessed"] or r["timely"]) and
                      (not r["timely"] or 0 <= t - r["sourceAt"] <= 5) and
                      r["allow"] is (not r["assessed"] or (r.get("forecast") or {}).get("action") != "avoid"))
                lead.append(r)
                if r["branch"]:
                    branches[r["family"]].append(r)
            elif r["book"] == "idle":
                check(r["family"] == r["tags"][0] and set(r["tags"]) <= FAMILIES.keys() and
                      len(set(r["tags"])) == len(r["tags"]) and
                      (not set(r["tags"]).intersection(("vacuum","premium","trend","cover","failedHigh","failedLow"))
                       or (r["features"].get("flow") or 0)>0) and
                      _pos(r["features"]["bid"]) and r["features"]["bid"] <= r["features"]["ask"] and
                      r["features"]["bid"] >= .98*r["features"]["ask"]-1e-9)
                idle[t].append(r)
                if r["eligible"]:
                    side = (r["expiry"],r["rr"])
                    check(t-cooled.get(side,0)>=180)
                    cooled[side] = t
                    extra.append(r)
            else:
                check(r["book"] in BOOKS[2:] and r["family"] == r["book"] and r["eligible"])
                branches[r["book"]].append(r)
        elif kind == "funded":
            ident = r["id"]
            check(ident in ideas and ident not in bought and ident not in finished)
            bought[ident] = r
        elif kind == "path":
            ident = r["id"]
            check(ident in ideas and ident not in finished)
            if ident in interrupted:
                check(r["reason"] == "interrupted" and r.get("outcome") == "unknown" and r["marks"] == [])
                interrupted.remove(ident)
            else:
                check(r["reason"] != "interrupted")
            obs.append(_observation(ideas[ident], bought.get(ident), r))
            completed[ident] = obs[-1]
            finished.add(ident)
        elif kind == "horizon":
            ident = r["id"]
            check(ident in finished and ident in bought and ident not in before_restart and r["grid"] in (60,120,360) and
                  type(r["grid"]) is int and r["at"]==r["t"] and r["offer"] is None)
            case, buy = completed[ident], bought[ident]
            seconds = r["grid"]*5
            check(seconds>max(map(int,case["later"]),default=0))
            net = _mark(ideas[ident],buy,r)
            case["later"][str(seconds)] = net
            if net>=.2*buy["debit"]:
                case["laterRunner"] = True
        elif kind.startswith("account_"):
            identity = (r["book"],r.get("id"))
            if kind == "account_signal":
                outstanding.add(identity)
            elif kind in ("account_sell","account_miss","account_fault"):
                outstanding.discard(identity)
            (main if r["book"] in ("A0","B","C","D") else variants).append(r)
        else:
            check(kind == "finish")
            end = r
    check(header and end and finished == ideas.keys() and end["first"] == header["at"] and
          end["accounts"]["at"] == end["at"] and len(intervals) == end["breaks"] and _units(end["publications"]))
    coverage = end["coverage"]
    for field in ("samples","capacity","missingBook","extendedCapacity","failures","bars"):
        check(type(coverage[field]) is int and 0<=coverage[field])
    ext = coverage["external"]
    check(all(type(x) is int and x>=0 for x in [ext["seen"],ext["accepted"],*ext["refused"].values(),
          *coverage["regimes"].values(),*coverage["refusals"].values()]))
    check(set(coverage["regimes"])==set(REGIMES) and sum(coverage["regimes"].values())==coverage["bars"]
          and ext["seen"]==ext["accepted"]+sum(ext["refused"].values()))
    for group in idle.values():
        check(len(group) == len({d["rr"] for d in group}))
        conflict = len(group) > 1
        rank = lambda d: (d["forecast"] or {}).get("lower", 0)
        check(all(rank(a) >= rank(b) for a,b in zip(group, group[1:])))
        pick = None if conflict else next((d for d in group if (d["forecast"] or {}).get("action") != "avoid"), None)
        check(all(d["conflict"] is conflict and d["eligible"] is (d is pick) for d in group))
    proof = (not resumptions and _time(day, "09:15")-2 <= header["at"] <= _time(day, "09:15")+5 and
             end["at"] >= _time(day, header["close"])-5 and header["build"] and
             end["publications"] >= (end["at"]-header["at"])/4.5)
    return dict(header=header, end=end, clean=bool(proof), rows=main, lead=lead, extra=extra, obs=obs,
                resumptions=resumptions,
                interruptions=intervals, branches=_branch(day, end, header["settings"], variants, branches, plan, intervals))


_fit = model257.fit
cells = model257.cells


def _forecasts(obs):
    out = []
    priced = [v for v in obs if v["ret"] is not None]
    paths = [v for v in obs if v["complete"]]
    def add(label, vs, key, fmt, detail):
        out.append(dict(label=label, n=len(vs), value=fmt(fmean(map(key, vs))) if vs and
                        (fmt is not percent or len(vs)>=12) else "Pending", detail=detail))
    percent = lambda x:f"{100*x:.1f}%"
    add("180s net per funded probe", priced, lambda s:s["net"], lambda x:f"₹{x:+,.2f}",
        "First later full bid, both charges. Overlapping probes cannot be added as account cash.")
    add("60s net per funded probe", [v for v in obs if v.get("minute") is not None], lambda s:s["minute"],
        lambda x:f"₹{x:+,.2f}", "Independent 60-second mark. No last-price substitution.")
    add("Positive at 180s", priced, lambda s:s["net"] > 0, percent, "Observed after-cost frequency.")
    for threshold in TARGETS:
        positive = threshold > 0
        add(f"Reached {threshold:+}% net", paths,
            lambda s:s["high"] >= threshold if positive else s["low"] <= threshold, percent,
            "36 full-size samples, every 5s through 180s. Between-sample touches are unknown.")
    add("Stayed inside ±2%", paths, lambda s:s["still"], percent, "Entire sampled path after fees.")
    add("First +5% when reached", [s for s in paths if s["move"]], lambda s:s["move"], lambda x:f"{x:.1f}s",
        "Mean scheduled horizon, conditional on reaching it. Bids may arrive up to 3s later.")
    add("Cheaper same quantity", [s for s in obs if s["cheaper"] is not None], lambda s:s["cheaper"], percent,
        "Lower full ask cost including fees at 5, 10 or 15s. All three required. Waiting could miss the trade.")
    add("Win forecast error", [s for s in priced if "brier" in s], lambda s:s["brier"], lambda x:f"{x:.3f}",
        "Brier score on later days only. Zero is perfect. No forecast means no test.")
    add("Return forecast error", [s for s in priced if "error" in s], lambda s:s["error"], lambda x:f"{x:.2f} pp",
        "Mean absolute difference from the frozen 180s return estimate.")
    money = lambda x:f"₹{x:+,.2f}"
    for secs in ("300","600","1800"):
        add(f"{secs}s net per funded probe", [s for s in obs if secs in s.get("later",{})],
            lambda s:s["later"][secs], money, "Separate later full-size bid. Missing horizons are never filled forward.")
    add("Official trade at actual sale", [v for v in obs if "official" in v], lambda s:s["official"],money,
        "Matched by official source, contract and entry time. Includes estimated fills where recorded.")
    same = {v["uid"]:v for v in priced if v.get("ridgeError") is not None}
    for label,key in (("Frozen groups","error"),("Earlier feature model","ridgeError")):
        add(label+" · matched error",list(same.values()),lambda s:s[key],lambda x:f"{x:.2f} pp",
            "180s absolute error on the same later decisions. Feature model requires 200 distinct cases over 40 dates.")
    funded = [s for s in obs if s["funded"]]
    for k in (20,-10):
        v = model257.rates(funded,k)
        out.append(dict(label=f"Possible {k:+}% hits", n=v["n"],
                        value=f"{v['lower']:.1%} to {v['upper']:.1%}" if v["n"]>=12 else "Pending",
                        detail=f"{v['known']} witnessed, {v['unknown']} unresolved. Includes partially sampled paths."))
    return out


def _book_choices(records, current, release, *, state=None, through=None, advance=True):
    """Prospective per-source experiment. A first pass registers a separate confirmation."""
    future, display = {}, []
    if state is None:
        state = {}
    dates = [r.get("day") for r in records]
    try:
        valid_dates = all(date.fromisoformat(d).isoformat()==d and d<=through for d in dates)
    except (ValueError, TypeError):
        valid_dates = False
    unique = valid_dates and len(set(dates))==len(dates)
    for book in BOOKS:
        mode = current.get(book, "protect")
        order = _ORDERS[book]
        prior = state.get(book,{})
        if prior.get("mode")!=mode:
            prior = dict(mode=mode,attempts=0,phase="first")
        sources = [x["branches"][book] for x in records if book in x["branches"] and
                   x["branches"][book]["mode"]==mode]
        valid = [r for r in sources if all(r[v]["valid"] and not r[v]["missed"] and
                 not r[v].get("excludedTrades") for v in ("base","test"))]
        diff = [_paise(r["test"]["net"])-_paise(r["base"]["net"]) for r in valid
                if _paise(r["test"]["net"])!=_paise(r["base"]["net"])]
        action, next_mode = "Collecting", mode
        phase = prior["phase"]
        adjusted = None
        reason = "Results sealed. Rule held through the comparison."
        state[book] = prior
        if phase=="review":
            action = "Owner review"
            reason = f"Replicated through {prior['through']}. No live change."
        elif release and (not unique or phase=="confirm" and
                          (not prior.get("through") or any(d<=prior["through"] for d in dates))):
            action = "Held fixed"
            reason = "Duplicate, invalid or overlapping test dates. Independent evidence required."
        elif release:
            losses = sum(d["test"]["lost"]-d["base"]["lost"] for d in valid)
            fallen = sum(d["test"]["runners"]<d["base"]["runners"] for d in valid)
            worse = max((d["test"]["drawdown"] for d in valid),default=0)>max(
                    (d["base"]["drawdown"] for d in valid),default=0)
            reason = (f"Losses {losses:+}, net ₹{sum(diff)/100:+,.2f}, fewer runners on {fallen} days. "
                      f"{len(valid)}/{len(sources)} verified source dates, {len(diff)} different.")
            attempts = prior["attempts"] + 1
            # One paired net difference per changed session. Use all ten
            # predeclared sources, even when some books had no activity.
            # Apply the same test in discovery and independent confirmation.
            raw = cycle._sign_flip_pct([v/100 for v in diff]) if len(diff)>=8 else None
            if raw is not None:
                adjusted = min(100, raw * len(BOOKS))
                reason += f" Sign-flip across {len(BOOKS)} books · adjusted {adjusted:.3f}% (limit 5%)."
            if not advance:
                action = "Held fixed"
                reason += " Comparison frozen or coverage insufficient. No promotion."
            elif len(valid)<.9*len(sources):
                action = "Incomplete · retry"
                state[book] = dict(mode=mode, attempts=attempts,phase="first",through=through)
            elif (adjusted is not None and adjusted<=5 and sum(diff)>max(diff) and
                  losses<=0 and not fallen and not worse):
                confirmed = phase=="confirm"
                action = "Owner review" if confirmed else "Registered for confirmation"
                state[book] = dict(mode=mode, attempts=attempts, phase="review" if confirmed else "confirm",
                                   through=through, first=prior.get("first",through))
            else:
                next_mode = order[(order.index(mode)+1)%len(order)]
                action = ("Failed" if len(diff)>=8 else "Sparse" if diff else
                          "No effect" if sources else "Silent") + " · rotate"
                state[book] = dict(mode=next_mode, attempts=attempts,phase="first",through=through)
                reason += f" Next test · {MENU[next_mode].lower()}."
            reason += f" Blocks assessed · {state[book]['attempts']}."
        elif phase=="confirm":
            action = "Confirming independently"
        future[book] = next_mode
        display.append(dict(book=book, name=MENU[mode], status=action, reason=reason))
        if adjusted is not None:
            display[-1]["adjustedPct"] = adjusted
    return future, display


def _shadow(history, mark, release, dates=None):
    """Deduplicate on the original economic ledger, including per-profile pooling."""
    rows, seen, linked = [], defaultdict(list), defaultdict(int)
    per_rule = defaultdict(lambda: defaultdict(list))
    for d in history[-20:]:
        if not mark or d.get("mark")!=mark or (dates is not None and d["day"] not in dates):
            continue
        for s in d.get("shadow", []):
            book, rule = s["name"], s.get("rule")
            if book not in PROFILES or rule!=PROFILES[book] or s["status"] not in ("Better","Worse","Equal"):
                continue
            if s.get("same_as"):
                linked[book]+=1
            elif _number(s.get("delta_rs")):
                seen[book].append(s)
                per_rule[rule][d["day"]].append(s["delta_rs"])
    for book, rule in PROFILES.items():
        changes = [s["delta_rs"] for s in seen[book]]
        status = "Sealed"
        reason = "Existing Shadow 24 comparison. No new order or capital allocation."
        if release:
            pooled = [fmean(v) for v in per_rule[rule].values()]
            reason = f"{len(changes)} distinct changed dates, {linked[book]} duplicate paths excluded."
            if pooled:
                profile = f" Profile average ₹{fmean(pooled):+,.2f} across {len(pooled)} equally weighted dates."
            status = "Awaiting evidence"
            if len(changes)>=8:
                removed = sum(s.get("omitted_rs",0) for s in seen[book])
                added = sum(s.get("added_rs",0) for s in seen[book])
                status = "Review independently" if sum(changes)-max(changes)>0 else "Rework needed"
                reason += (f" Without best day ₹{sum(changes)-max(changes):+,.2f}. Omitted ₹{removed:+,.2f}, "
                           f"added ₹{added:+,.2f}.")
                if removed<0:
                    reason += " Inspect rejected winners before widening this veto."
                elif added<0:
                    reason += " Inspect replacement losses before testing another entry."
                else:
                    reason += " Check shared fills, fees and timing before crediting the veto."
        rows.append(dict(book=book, name=rule.replace("_"," ").capitalize(), status=status, reason=reason,
                         profile=profile if release and pooled else None))
    return rows


def _band(v):
    return f" Research band {v['lower']:+.2f}% to {v['upper']:+.2f}%."


def _groups(names, cases, by, model):
    rows = []
    for key, label in names.items():
        selected = [s for s in cases if s[by] == key]
        priced = [s["ret"] for s in selected if s["ret"] is not None]
        cell = model.get(key) if by=="f" else None
        detail = f"{len(priced)}/{len(selected)} priced at 180s."
        if len(priced)>=12:
            detail += f" Mean after charges {fmean(priced):+.2f}%."
        state = "Insufficient evidence" if len(priced)<12 else "Observing"
        if cell:
            state = dict(observe="Observing", avoid="Test skipping", prefer="Priority candidate")[cell["action"]]
            detail += f" Equal-day estimate {cell['mean']:+.2f}% over {cell['days']} days."+_band(cell)
            if cell.get("possible20",{}).get("n",0)>=12:
                hit = cell["possible20"]
                detail += f" Possible +20% hits {hit['lower']:.1%} to {hit['upper']:.1%} including missing marks."
            if cell["rates"]:
                detail += f" +20% reached on {cell['rates']['20']:.1%} of {cell['paths']} complete paths."
        if by=="r":
            learned = [f for f in FAMILIES if f+"/"+key in model]
            detail += f" {len(learned)} setup estimates with regime evidence."
            if learned:
                f = max(learned, key=lambda f:model[f+"/"+key]["n"])
                v = model[f+"/"+key]
                detail += f" Most data · {FAMILIES[f]} {v['mean']:+.2f}% pooled, {v['days']} days."+_band(v)
        rows.append(dict(name=label,status=state,detail=detail))
    return rows


def _through(day):
    from apex import config
    t, count = date.fromisoformat(day), 0
    for _ in range(80):
        t += timedelta(days=1)
        count += int(config.is_trading_day(t))
        if count == trial.BLOCK:
            return t.isoformat()
    raise ValueError("No scheduled comparison window")


def _next(day, method, plan, result, model, variants):
    if not result["released"]:
        return plan
    if result["nomination"]:
        return dict(plan, until=_through(day)) if plan != EMPTY else EMPTY
    return dict(asOf=day, method=method, until=_through(day), cells=model, variants=variants)


def unavailable(day, why):
    return dict(day=day, status="Evidence withheld", next="Check the observer journal at the next close.",
                blockers=[why], learning={}, opportunities=[], regimes=[], variants=[], accounts={})


def _decision_version():
    """Separate outcome logic from the independent full-file review seal.

    Keep formulas, filters, gating constants and all observer inputs in the
    evidence identity. A change to a dashboard label or ideas.py is harmless.
    """
    skip = {"_forecasts","_band","_groups","_shadow","unavailable","public","_panel"}
    keep = {"evolution_learning": None, "challenge254": None, "evolution_model257": None,
            "evolution_round":{"window","_sign_flip_pct","review_policy"},
            "evolution_studies":{"_near","_buy"}, "evolution_accounts":{"_runner","_priced","_num","_eq"},
            "evolution_sr":{"_fees","_booked","_paise","_checked","_time"},
            "evolution_evidence":{"_number","_rows"}, "opportunity234":{"_fresh","_pos","_units"}}
    logic = {}
    for module, names in keep.items():
        root = ast.parse(Path(__file__).with_name(module+".py").read_bytes())
        parts = []
        for node in root.body:
            name = getattr(node,"name",None)
            if name in skip or names is not None and name not in names:
                continue
            if isinstance(node,ast.Expr) and isinstance(node.value,ast.Constant):
                continue
            if isinstance(node,ast.FunctionDef) and ast.get_docstring(node) is not None:
                node.body=node.body[1:]
            if isinstance(node,ast.Assign) and any(getattr(t,"id",None) in {"FAMILIES","REGIMES","MENU"}
                                                   for t in node.targets):
                parts.append(sorted(k.arg for k in node.value.keywords))
            else:
                parts.append(ast.dump(node))
        logic[module]=parts
    return cycle._digest([logic,trial.rounds.MIN_CLEAN,trial.rounds.MIN_DIFFERENT,cycle.review_policy()])


def _catch_up(day, accounts, settings):
    _, dates = cycle.window(day,register=[{"from":trial.FIRST,"sessions":trial.BLOCK}])
    if not dates or dates[0] <= trial.FIRST:
        return None
    end = trial._previous(dates[0])[0]
    _, period = cycle.window(end, register=[{"from":trial.FIRST,"sessions":trial.BLOCK}])
    days = {p["day"] for p in accounts}
    if end in days or not days.intersection(period):
        return None
    result = trial.evaluate(end,[],{},[],settings,accounts,version=None,clean=False,
                            missingReason="Scheduled close unavailable. Recovered from earlier sealed dates.")
    return _retrospective(result)


def _retrospective(result):
    # The next block has already opened. It cannot be made a confirmation
    # retroactively, even if the preceding evidence passed the screen.
    if result["nomination"]:
        result.update(retrospective=result["nomination"], nomination=None, status="Retrospective",
                      decision="Screen passed after the next open. No retrospective registration.",
                      followup="Require fresh discovery. Nothing was changed at open.")
    return result


def _panel(day,record,issues,cases,model,rows,history,mark):
    accounts = record["accounts"]
    priced = sum(s["ret"] is not None for s in cases)
    idle = [s for s in cases if s["f"] in FAMILIES]
    learning = dict(eligible=len(cases), priced=priced, unknown=len(cases)-priced, asOf=day, forecasts=_forecasts(cases))
    for source in BOOKS[:2]:
        group = [s for s in cases if s["f"] == source]
        v = model.get(source)
        learning["forecasts"].append(dict(label=source+" · lead entries", n=len(group),
            value=f"{v['mean']:+.2f}%" if v else "Pending", detail=(f"Equal-day 180s return, {v['days']} days. "
                f"Candidate action · {v['action']}."+_band(v) if v else "A thin sample cannot veto a purchase.")))
    next_step = accounts["followup"]
    if record["plan"] != EMPTY:
        next_step += " Research rules frozen through "+record["plan"]["until"]+"."
    elif not accounts["released"]:
        next_step += " The initial trial uses fixed signals. Updating estimates cannot change this block."
    coverage = record["coverage"]
    if coverage.get("capacity") or coverage.get("extendedCapacity"):
        issues.append("Probe capacity reached. Unobserved horizons were excluded.")
    if coverage.get("failures"):
        issues.append(f"{coverage['failures']} invalid observations. Review coverage before interpreting results.")
    if coverage.get("missingBook"):
        issues.append(f"{coverage['missingBook']} publications had unavailable source books.")
    return dict(day=day, status=accounts["status"] if record["clean"] or accounts["released"] else "Today's evidence excluded",
                next=next_step, blockers=issues, learning=learning,coverage=coverage,
                recovered=trial.public(record["recovered"]) if record.get("recovered") else None,
                opportunities=_groups(FAMILIES,idle,"f",model), regimes=_groups(REGIMES,cases,"r",model),
                variants=rows+_shadow(history,mark,accounts["released"],accounts["dates"]), accounts=trial.public(accounts))


def close(data, snapshot, lead, history):
    day, mark = snapshot["day"], snapshot.get("mark")
    prior = [d["automation254"] for d in history[:-1] if d.get("automation254")]
    previous = prior[-1] if prior else {}
    settings, method = _settings(),method_id()
    frozen = previous.get("plan", EMPTY)
    if frozen != EMPTY and (frozen["until"] < day or frozen.get("method") != method):
        frozen = EMPTY
    snapshot["automation254"] = dict(day=day, clean=False, plan=frozen)
    earlier = [r for p in prior for r in (p.get("recovered"),p.get("accounts")) if r]
    recovered = _catch_up(day,earlier,settings)
    if recovered:
        earlier.append(recovered)
    path = Path(data)/"evidence"/f"evolution-{day}.jsonl"
    issues, proof = [], None
    if path.is_file():
        try:
            proof = read(path,day)
        except (KeyError,ValueError,TypeError,IndexError,ArithmeticError,OSError,RecursionError) as exc:
            issues.append(f"Evolution journal failed verification ({type(exc).__name__}).")
    else:
        issues.append("No closed Evolution journal. Missing observations are excluded.")
    last = next((p for p in reversed(prior) if p.get("identity")), {})
    logic = _decision_version()
    identity = cycle._digest([mark,method,settings,logic]) if mark else (
        last.get("identity") if last.get("logic")==logic and last.get("method")==method else None)
    adoption = trial.adoptions(data,prior)
    if not proof:
        accounts = trial.evaluate(day,[],{},[],settings,earlier,version=None,clean=False,adoptions=adoption,
                                  missingReason=issues[0])
        coverage = {}
    else:
        header, end = proof["header"], proof["end"]
        ledger = snapshot["accounts"].get("conductor", {})
        for span in proof["resumptions"]:
            start, stop = (datetime.fromtimestamp(span[k], IST).strftime("%H:%M:%S") for k in ("previous","at"))
            issues.append(f"Observer restarted · {start} to {stop} IST ({span['seconds']:.2f}s). "
                          f"{span['unknown']} paths and {span['unknownAccounts']} account orders unknown, "
                          f"{span['unfinishedHorizons']} longer observations interrupted.")
        if not proof["clean"]:
            issues.append("Observer start, end or publication coverage was incomplete.")
        if not mark or snapshot.get("issues") or snapshot.get("late") or not ledger.get("valid") or ledger.get("coverage_issues"):
            issues.append("The official session or launch version did not reconcile.")
        official = {(t["key"],t["t_in"]):t for t in lead}
        if ledger.get("trades")!=len(lead) or any(
                official.get((r["key"],r["sourceAt"]),{}).get("src")!=r["family"] for r in proof["lead"]):
            issues.append("The official purchase count or the linked source differs.")
        if not end["coverage"]["samples"] and not lead:
            issues.append("No usable option sample or official position was observed.")
        plan = header["plan"]
        if plan != frozen:
            issues.append("The plan loaded at open differs from the prior sealed plan.")
        version = cycle._digest([identity,plan["cells"],plan["variants"]])
        accounts = trial.evaluate(day, proof["rows"], end["accounts"], lead, settings,
            earlier, version=version, clean=not issues,decisions=proof["extra"], pairDecisions=proof["lead"],
            adoptions=adoption,interruptions=proof["interruptions"])
        coverage = dict(end["coverage"],breaks=end["breaks"])
        if proof["resumptions"]:
            coverage["resumptions"] = proof["resumptions"]
    late_close = bool(snapshot.get("late") and accounts["released"])
    if late_close:
        _retrospective(accounts)
    clean = not issues and accounts["leadClean"] and not accounts["today"]["faults"].get("session")
    record = dict(day=day, method=method, logic=logic, identity=identity, clean=clean, accounts=accounts,
                  coverage=coverage, observations=proof["obs"] if clean else [],
                  branches=proof["branches"] if clean else {}, plan=frozen)
    if recovered:
        record["recovered"] = recovered
    compatible = [p for p in prior[-59:] if identity and p.get("clean") and p.get("identity")==identity]
    prev = compatible[-1] if compatible else {}
    for case in record["observations"]:
        if case["origin"]=="lead":
            t = official[case["key"],case["paired"]]
            case.update(official=t["net_rs"],officialRunner=trial._runner(t))
        if (error:=model257.score(prev.get("ridge"),case)) is not None:
            case["ridgeError"] = error
    recent = compatible+([record] if clean else [])
    cases = [s for p in recent for s in p["observations"]]
    model = cells(cases)
    record["ridge"] = model257.ridge(cases,day)
    # Do not renew a silent or broken block as a successful experiment.
    release = accounts["released"]
    window = [p for p in recent if p["day"] in accounts["dates"]]
    advance = (not late_close and accounts["clean"]>=trial.rounds.MIN_CLEAN and len(window)>=trial.rounds.MIN_CLEAN
               and not accounts["changed"] and not accounts["nomination"])
    book_state = dict(previous.get("bookState",{})) if previous.get("identity")==identity and not recovered else {}
    # Incomplete side books may delay their own experiments only.
    branch_advance = advance and sum(not p["coverage"].get("missingBook") for p in window)>=trial.rounds.MIN_CLEAN
    variants, rows = _book_choices(window, frozen["variants"], release, state=book_state,through=day,
                                   advance=branch_advance)
    record["bookState"] = book_state
    if late_close:
        # Recovery is allowed to publish the result, never a new morning plan.
        record["plan"] = frozen
    elif release and not advance:
        if frozen!=EMPTY:
            record["plan"] = dict(frozen,until=_through(day))
    else:
        record["plan"] = _next(day,method,frozen,accounts,model,variants)
    snapshot["automation254"] = record
    public = _panel(day,record,issues,cases,model,rows,history,mark)
    if earlier and not recovered and earlier[-1].get("retrospective") and accounts["days"]==1:
        public["recovered"] = trial.public(earlier[-1])
    return public
