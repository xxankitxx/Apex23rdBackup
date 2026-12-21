"""Display-only AVWAPs in the low-priority observer. No tape readers or engine hooks.

Use current exchange average x cumulative quantity, same-contract end-of-session
summaries, and the existing completed minute journal for confirmed futures pivots.
"""
from datetime import date, datetime, timedelta
import json
import math
from pathlib import Path
import statistics
import time

from . import config, fsutil
from .option_swings import OptionSwings


def prior_day(day):
    d = date.fromisoformat(day)
    for _ in range(15):
        d -= timedelta(days=1)
        if config.is_trading_day(d):
            return d.isoformat()
    raise ValueError("No preceding session")


def month(day):
    return config.monthly_expiry(datetime.fromisoformat(day + "T09:15:00").replace(tzinfo=config.IST)).isoformat()


def read(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def positive(x):
    return type(x) in (float, int) and math.isfinite(x) and x > 0


def pair(v):
    return (v[0], v[1]) if isinstance(v, (tuple, list)) and len(v)>=2 and positive(v[0]) and positive(v[1]) else None


def blend(*parts):
    if not parts or not all(pair(r) for r in parts):
        return None
    return round(sum(r[0]*r[1] for r in parts)/sum(r[1] for r in parts), 2)


def option_closes(data, day):
    """Each nightly block names its source day and the contract expiry it actually saw."""
    result = {}
    for block in [*(data.get("days") or {}).values(), data.get("next")]:
        if not isinstance(block, dict) or block.get("asof") != day or not block.get("expiry"):
            continue
        for k, row in (block.get("avwap") or {}).items():
            if pair(row):
                result[block["expiry"]+"|"+k] = pair(row)
    return result


def minutes(path, completed):
    """Select only complete bars. A restart may rewrite the current minute."""
    bars = {}
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                    i = r["b"]
                    if type(i) is not int or not 0 <= i < completed:
                        continue
                    h,l,c,v = (r[k] for k in ("h","l","c","v"))
                    if all(positive(x) for x in (h,l,c)) and l <= c <= h and v>=0 and math.isfinite(v):
                        bars[i] = (h,l,c,v)
                except (ValueError, TypeError, KeyError):
                    continue
    except OSError:
        pass
    return bars


def average(bars, start, end):
    """Completed 1m HLC3 approximation. Never bridge an absent minute."""
    value = qty = 0.
    for i in range(start,end):
        if i not in bars:
            return None
        h,l,c,v = bars[i]
        value += (h+l+c) / 3 * v
        qty += v
    return (value/qty,qty) if qty>0 else None


def clock(m):
    return "%02d:%02d" % divmod(555+m,60)


def swings(bars, end):
    """One local high and low in the last 90 finished bars. Require two later
    bars and rank displacement in typical ranges with volume and recency."""
    start = end
    while start > max(0, end-90) and start-1 in bars:
        start -= 1
    if end-start < 5:
        return []
    seq = [bars[i] for i in range(start,end)]
    typical = max(.05, statistics.median(h-l for h,l,c,v in seq))
    volume = max(1., statistics.median(v for h,l,c,v in seq))
    result = []
    for label, index, sign in (("high",0,1),("low",1,-1)):
        top, best = 0., None
        for k in range(start+2, end-2):
            margin = min(sign*(bars[k][index]-bars[j][index]) for j in (k-2,k-1,k+1,k+2))
            if margin <= 0 or not bars[k][3]:
                continue
            retreat = max(sign*(bars[k][index]-bars[j][1-index]) for j in (k+1,k+2))
            strength = (margin+retreat)/typical*(1+min(2,bars[k][3]/volume)/4)/(1+(end-k-3)/30)
            if strength > top:
                top, best = strength,k
        if best is not None:
            result.append(dict(kind=label, start=clock(best), known=clock(best+3),
                               line=blend(average(bars,best,end))))
    return result


def observations(items, snap, now, stable=None, samples=None, marks=None):
    """Read cumulative fields, never add quotes as if each were a fresh trade."""
    active, far, future, expiry, future_exp = {}, {}, None, None, None
    for it in items:
        if it["kind"]!="opt" and it["key"]!="NIFTY|FUT":
            continue
        if stable is not None and not stable[it["id"]]:
            continue
        r = snap[it["id"]]
        val = pair([float(r["avg"]),float(r["ttq"])])
        if not val or not 0 <= now - int(r["recv_ns"])/1e9 <= 5 or not -2 <= now - float(r["ltt"]) <= 60:
            continue
        if it["key"]=="NIFTY|FUT":
            future, future_exp = val,it["expiry"]
            mark_key = "FUT"
        elif it["key"].startswith("NIFTY|OPT|"):
            if it["week"]==0:
                expiry = it["expiry"]
                if samples is not None and now-float(r["ltt"])<=5:
                    samples[it["key"][10:]] = (it.get("token"),float(r["ltp"]),*val)
            (active if it["week"]==0 else far)[it["key"][10:]] = val
            if it["week"]!=0 or not it["key"].startswith("NIFTY|OPT|"+expiry+"|"):
                continue
            mark_key = it["key"][len(expiry)+11:]
        else:
            continue
        if marks is not None:
            # Depth updates can refresh recv_ns without a new last trade.
            price = float(r["ltp"])
            printed = float(r["ltt"])
            if positive(price) and 0 <= now-printed <= 5:
                marks[mark_key] = [price, min(printed, int(r["recv_ns"])/1e9)]
    return active, far, future, expiry, future_exp


class Anchors:
    def __init__(self, day, paper=None, learning=None):
        self.day = day
        self.prev = prior_day(day)
        self.older = prior_day(self.prev)
        self.paper = Path(paper or config.PAPER_DIR)
        self.folder = Path(learning or config.LEARN_DIR)
        self.month = month(day)
        self.open = datetime.fromisoformat(day+"T09:15:00").replace(tzinfo=config.IST).timestamp()
        d = read(self.folder / "fall_levels.json")
        self.closes, self.futures, self.methods = {}, {}, {}
        for prior in (self.prev,self.older):
            saved = read(self.folder / ("observer_close_"+prior+".json"))
            self.closes[prior] = option_closes(d,prior)
            if saved.get("day")==prior:
                # Preserve the previous-session rule used by Side Watch. Supplement
                # missing contracts only, notably the next week around expiry.
                for k,v in saved.get("options",{}).items():
                    if pair(v):
                        self.closes[prior].setdefault(k, pair(v))
            if month(prior)!=self.month:
                continue
            if saved.get("day")==prior and saved.get("future_exp")==self.month and pair(saved.get("future")):
                self.futures[prior] = pair(saved["future"])
                self.methods[prior] = "snapshot"
            else:
                hist = minutes(self.paper / ("avwap_"+prior+".jsonl"),375)
                value = average(hist,0,375)
                if value:
                    self.futures[prior] = value
                    self.methods[prior] = "1m HLC3 to 15:30"
        self.end, self.pivots, self.last_save = -1, [], 0.
        self.version, self.items = None, []
        self.swings = OptionSwings()

    def view(self, now, active, far, future, expiry, future_exp):
        end = int((now-self.open)//60)
        if end < 0 or end > 390:
            return None
        a,b = self.prev,self.older
        if future_exp != self.month:
            future = None
        if self.end != end and 0 < end <= 390:
            bars = minutes(self.paper / ("avwap_"+self.day+".jsonl"),end)
            self.pivots = swings(bars,end)
            if end-1 in bars:
                self.end = end
        prior = self.futures.get(a)
        older = self.futures.get(b)
        future_lines = dict(expiry=future_exp, today=blend(future), previous=blend(prior,future),
                            second=blend(older,prior,future), methods=self.methods,
                            pivots=self.pivots if future and self.end==end else [])
        options = {}
        for k,v in active.items():
            if not expiry or not k.startswith(expiry+"|"):
                continue
            p,q = self.closes[a].get(k), self.closes[b].get(k)
            options[k[len(expiry)+1:]] = [blend(v),blend(p,v),blend(q,p,v)]
        # Keep both weeks near the close, including the next-week rows absent from a
        # single-front-week nightly summary. Never replace a missing leg with zero.
        close_h, close_m = config.session_clock(datetime.fromtimestamp(now,config.IST))["close"]
        left = self.open + ((close_h-9)*60 + close_m-15)*60 - now
        if 0 < left <= 35 and now-self.last_save>=5:
            path = self.folder / ("observer_close_"+self.day+".json")
            saved = read(path)
            if saved.get("day")!=self.day:
                saved = dict(day=self.day, options={})
            saved["options"].update({**active, **far})
            if future:
                saved.update(future=future,future_exp=future_exp)
            saved["asof"] = now
            fsutil.write_text(str(path),json.dumps(saved,allow_nan=False),budget_s=.05,must=False)
            self.last_save = now
        return dict(day=self.day, made=now, previous=a, second=b, expiry=expiry,
                    future=future_lines, options=options)

    def sample(self, table):
        v = int(table.c("reg_version"))
        if v!=self.version:
            reg = read(config.INSTRUMENTS_JSON)
            if reg.get("version")!=v:
                return None
            self.items = reg["items"]
            self.version = v
        if int(table.c("feed_state"))!=2:
            self.swings.reset()
            return None
        # A single pass without the engine reader's retry loop. A busy cash
        # row should never hold up or suppress an unrelated option anchor.
        from .table import copy_rows
        count = len(self.items)
        if not count or count>len(table.rows):
            return None
        rows = table.rows[:count]
        generation = int(table.c("reconnects"))
        before = rows["seq"].copy()
        snap = copy_rows(rows)
        after = rows["seq"].copy()
        stable = (before==after) & ((before & 1)==0)
        now = time.time()
        if (v!=int(table.c("reg_version")) or int(table.c("feed_state"))!=2
                or generation!=int(table.c("reconnects"))):
            self.swings.reset()
            return None
        samples, marks = {}, {}
        obs = observations(self.items,snap,now,stable,samples,marks)
        result = self.view(now,*obs)
        if result is not None:
            if obs[4] != self.month:
                marks.pop("FUT",None)
            result.update(marks=marks, generation=generation)
            result["swings"] = self.swings.update(now-self.open,obs[3],generation,samples,
                                                  self.closes[self.prev])
        return result
