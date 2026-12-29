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
from .option_swings import GAP, OptionSwings, prominent


def prior_day(day):
    d = date.fromisoformat(day)
    for _ in range(15):
        d -= timedelta(days=1)
        if config.is_trading_day(d):
            return d.isoformat()
    raise ValueError("No preceding session")


AHEAD = 5.0      # a laptop clock running slow stamps honest prices a little in the future (24 Dec: 1 to 2 s all afternoon)


def not_ahead(stamp, received, now):
    """The time of a price, never later than now. Up to AHEAD seconds ahead is the laptop's clock: it counts from when it
    was received. Further ahead is returned as it is, and every reader below refuses it."""
    return received if now < stamp <= now + AHEAD else stamp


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
    days = data.get("days")
    for block in [*(days.values() if isinstance(days, dict) else ()), data.get("next")]:
        if (not isinstance(block, dict) or block.get("asof") != day
                or not isinstance(block.get("expiry"), str) or not isinstance(block.get("avwap"), dict)):
            continue
        for k, row in block["avwap"].items():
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
                    if (all(positive(x) for x in (h,l,c)) and l <= c <= h
                            and type(v) in (int, float) and v>=0 and math.isfinite(v)):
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
    """The most prominent confirmed high and low among today's finished bars.

    Ranked by prominence in typical one-minute ranges (option_swings.prominent),
    never by age, over the whole session and not only the last 90 bars. A pivot
    needs two later bars. Its AVWAP is the completed 1m HLC3 sum from the pivot
    minute; a pivot with an absent minute after it cannot be priced and yields
    to the next most prominent one.
    """
    if end-1 not in bars:
        return []
    first = min(i for i in bars if 0 <= i < end)
    idx = range(first, end)
    found = prominent([bars[i][0] if i in bars else None for i in idx],
                      [bars[i][1] if i in bars else None for i in idx],
                      [bool(i in bars and bars[i][3]) for i in idx], open_left=first == 0)
    result = []
    for label in ("high", "low"):
        for order, p in enumerate(x for x in found if x["kind"] == label):
            best = first+p["i"]
            line = blend(average(bars, best, end))
            if line is None:
                continue
            result.append(dict(kind=label, start=clock(best), known=clock(best+3), line=line,
                               rank=round(p["importance"], 2), prominence=round(p["prominence"], 2),
                               reach=p["reach"], order=order+1))
            break
    return result


def session_swings(bars, total):
    """A finished session's most prominent high and low with the HLC3 sum from
    each pivot minute to that session's last bar. None when a minute is absent."""
    if not bars or total-1 not in bars:
        return []
    first = min(i for i in bars if 0 <= i < total)
    idx = range(first, total)
    found = prominent([bars[i][0] if i in bars else None for i in idx],
                      [bars[i][1] if i in bars else None for i in idx],
                      [bool(i in bars and bars[i][3]) for i in idx], open_left=first == 0)
    result = []
    for label in ("high", "low"):
        for p in (x for x in found if x["kind"] == label):
            best = first+p["i"]
            part = average(bars, best, total)
            if part:
                result.append(dict(kind=label, start=clock(best), part=part,
                                   rank=round(p["importance"], 2), prominence=round(p["prominence"], 2)))
                break
    return result


def extreme(r, name):
    """Exchange day high or low when the row carries one. Optional evidence."""
    try:
        x = float(r[name])
    except (KeyError, ValueError, TypeError, IndexError):
        return None
    return x if math.isfinite(x) and x > 0 else None


def observations(items, snap, now, stable=None, samples=None, marks=None, *, opened=None, wide=None):
    """Read cumulative fields, never add quotes as if each were a fresh trade.

    `samples` keeps the original rule (last trade within five seconds). `wide`
    also keeps a contract whose quote row is fresh and whose last trade is at
    most 60 s old, with the exchange day high and low, for the day candles."""
    active, far, future, expiry, future_exp = {}, {}, None, None, None
    for it in items:
        if it["kind"]!="opt" and it["key"]!="NIFTY|FUT":
            continue
        if stable is not None and not stable[it["id"]]:
            continue
        r = snap[it["id"]]
        val = pair([float(r["avg"]),float(r["ttq"])])
        # An exchange clock ahead of this sample must not create a future wick.
        received = int(r["recv_ns"])/1e9
        printed = not_ahead(float(r["ltt"]), received, now)
        if opened is not None and printed < opened:
            continue
        trade_age = now - printed
        if not 0 <= now - received <= 5 or not 0 <= trade_age <= 60:
            continue
        if opened is not None and received < opened:
            continue
        if it["key"]=="NIFTY|FUT":
            future, future_exp = val,it["expiry"]
            mark_key = "FUT"
        elif isinstance(it.get("expiry"), str) and it["key"].startswith("NIFTY|OPT|"+it["expiry"]+"|"):
            contract = it["key"][10:]
            if it["week"]!=0:
                if val:
                    far[contract] = val
                continue
            expiry = it["expiry"]
            if val:
                active[contract] = val
                if samples is not None and trade_age <= 5:
                    samples[contract] = (it.get("token"),float(r["ltp"]),*val)
                if wide is not None:
                    wide[contract] = (it.get("token"),float(r["ltp"]),*val,extreme(r,"high"),extreme(r,"low"))
            mark_key = it["key"][len(expiry)+11:]
        else:
            continue
        if marks is not None:
            # A fresh price can show a retest even when the cumulative fields
            # required by AVWAP are missing. Depth cannot refresh trade time.
            price = float(r["ltp"])
            if positive(price) and 0 <= now-printed <= 5:
                marks[mark_key] = [price, min(printed, received)]
    return active, far, future, expiry, future_exp


class Anchors:
    def __init__(self, day, paper=None, learning=None, *, persist=True):
        self.persist = persist
        self.day = day
        self.prev = prior_day(day)
        self.older = prior_day(self.prev)
        self.paper = Path(paper or config.PAPER_DIR)
        self.folder = Path(learning or config.LEARN_DIR)
        self.month = month(day)
        self.open = datetime.fromisoformat(day+"T09:15:00").replace(tzinfo=config.IST).timestamp()
        d = read(self.folder / "fall_levels.json")
        self.closes, self.futures, self.methods, self.earlier = {}, {}, {}, {}
        self.option_swings = {}
        for prior in (self.prev,self.older):
            saved = read(self.folder / ("observer_close_"+prior+".json"))
            self.closes[prior] = option_closes(d,prior)
            if saved.get("day")==prior and isinstance(saved.get("options"), dict):
                # Preserve the previous-session rule used by Side Watch. Supplement
                # missing contracts only, notably the next week around expiry.
                for k,v in saved.get("options",{}).items():
                    if pair(v):
                        self.closes[prior].setdefault(k, pair(v))
            # Swing sums this observer saved near that session's close. Absent
            # for any session it did not record; never rebuilt from elsewhere.
            kept = saved.get("swings") if saved.get("day")==prior else None
            if isinstance(kept, dict):
                self.option_swings[prior] = {
                    k: [r for r in rows if isinstance(r, list) and len(r)==5 and r[0] in ("high","low")
                        and isinstance(r[1], str) and pair(r[2:4]) and positive(r[4])]
                    for k,rows in kept.items() if isinstance(rows, list)}
            if month(prior)!=self.month:
                continue
            journal = None
            if saved.get("day")==prior and saved.get("future_exp")==self.month and pair(saved.get("future")):
                self.futures[prior] = pair(saved["future"])
                self.methods[prior] = "snapshot"
            else:
                journal = hist = minutes(self.paper / ("avwap_"+prior+".jsonl"),config.CONTINUOUS_MINUTES)
                value = average(hist,0,config.CONTINUOUS_MINUTES)
                if value:
                    self.futures[prior] = value
                    self.methods[prior] = "1m HLC3 to 15:30"
            # Prior-session swing anchors for the same futures month. They need
            # that session's own minute journal; nothing is rebuilt or guessed.
            if prior in self.futures:
                if journal is None:
                    journal = minutes(self.paper / ("avwap_"+prior+".jsonl"),config.CONTINUOUS_MINUTES)
                self.earlier[prior] = session_swings(journal,config.CONTINUOUS_MINUTES)
        self.end, self.pivots, self.last_save = -1, [], 0.
        self.version, self.items = None, []
        self.swings = OptionSwings()
        self._pivot_path = self.folder / ("observer_pivots_"+day+".jsonl")
        self._pivot_loaded = False
        self._pivot_saved = -1

    def _saved_minutes(self, expiry):
        """Bounded day journal. An incomplete last write cannot create a bar."""
        last = -1
        try:
            with self._pivot_path.open("rb") as src:
                for _ in range(config.FO_BAR_CAPACITY*3):
                    line = src.readline(256*1024)
                    if not line or len(line)>=256*1024:
                        break
                    if not line.endswith(b"\n"):
                        continue
                    try:
                        packet = json.loads(line)
                    except (ValueError, RecursionError):
                        continue
                    if not (isinstance(packet, list) and len(packet)==5 and
                            packet[:3]==[1, self.day, expiry] and type(packet[3]) is int
                            and last<packet[3]<config.FO_BAR_CAPACITY):
                        continue
                    last = packet[3]
                    yield last, packet[4]
        except OSError:
            return

    def _sample_swings(self, elapsed, expiry, generation, samples, wide):
        minute, second = divmod(int(elapsed), 60)
        active = self.persist and expiry and 0 <= elapsed < config.FO_BAR_CAPACITY*60
        if active and not self._pivot_loaded:
            self._pivot_loaded = True
            self.swings.recover(expiry, generation, minute, self._saved_minutes(expiry))
            self._pivot_saved = minute-1
        result = self.swings.update(elapsed, expiry, generation, samples, self.closes[self.prev], wide)
        # After GAP seconds no additional valid bar can close for minute-1.
        # This runs only in the independent writer. No retry or lock on the
        # market path, and no snapshot of the whole day on each observation.
        if active and second > GAP and minute-1 > self._pivot_saved:
            self._pivot_saved = minute-1
            bars = self.swings.closed_minute(minute-1)
            if bars:
                try:
                    packet = json.dumps([1,self.day,expiry,minute-1,bars],allow_nan=False,separators=(",",":"))
                    with self._pivot_path.open("a", encoding="utf-8", newline="\n") as out:
                        # A torn line at restart must not swallow the next good one.
                        out.write("\n"+packet+"\n")
                except (OSError, ValueError, TypeError):
                    pass   # Keep the observation. A missed checkpoint leaves a hole on restart.
        return result

    def view(self, now, active, far, future, expiry, future_exp, *, marks=None):
        end = int((now-self.open)//60)
        if end < 0 or end > config.FO_BAR_CAPACITY:
            return None
        a,b = self.prev,self.older
        if future_exp != self.month:
            future = None
        if self.end != end and 0 < end <= config.FO_BAR_CAPACITY:
            bars = minutes(self.paper / ("avwap_"+self.day+".jsonl"),end)
            self.pivots = swings(bars,end)
            if end-1 in bars:
                self.end = end
        prior = self.futures.get(a)
        older = self.futures.get(b)
        future_lines = dict(expiry=future_exp, today=blend(future), previous=blend(prior,future),
                            second=blend(older,prior,future), methods=self.methods,
                            pivots=self.pivots if future and self.end==end else [])
        # AVWAP from an earlier session's swing: that session's HLC3 sum from the
        # pivot, every whole session between, and today's exchange turnover.
        earlier = []
        for day, between in ((a,()),(b,(prior,))):
            for p in self.earlier.get(day,()) if future else ():
                line = blend(p["part"],*between,future)
                if line is not None:
                    earlier.append(dict(kind=p["kind"],day=day,start=p["start"],line=line,
                                        rank=p["rank"],prominence=p["prominence"],method="1m HLC3"))
        future_lines["earlier"] = earlier
        options, exact = {}, {}
        for k,v in active.items():
            if not expiry or not k.startswith(expiry+"|"):
                continue
            p,q = self.closes[a].get(k), self.closes[b].get(k)
            key = k[len(expiry)+1:]
            levels = options[key] = [blend(v),blend(p,v),blend(q,p,v)]
            # Preserve display rounding and the existing location score. Only
            # send extra precision at a displayed tie with a current mark.
            mark = marks.get(key) if marks else None
            if mark and mark[0] in levels[:2]:
                prior_exact = (p[0]*p[1]+v[0]*v[1])/(p[1]+v[1]) if p else None
                if levels[0] != v[0] or levels[1] != prior_exact:
                    exact[key] = [v[0], prior_exact]
        # Keep both weeks near the close, including the next-week rows absent from a
        # single-front-week nightly summary. Never replace a missing leg with zero.
        close_h, close_m = config.session_clock(datetime.fromtimestamp(now,config.IST))["close"]
        left = self.open + ((close_h-9)*60 + close_m-15)*60 - now
        if self.persist and 0 < left <= 35 and now-self.last_save>=5:
            path = self.folder / ("observer_close_"+self.day+".json")
            saved = read(path)
            if saved.get("day")!=self.day or not isinstance(saved.get("options"), dict):
                saved = dict(day=self.day, options={})
            saved["options"].update({**active, **far})
            saved["swings"] = self.swings.closing()
            if future:
                saved.update(future=future,future_exp=future_exp)
            saved["asof"] = now
            fsutil.write_text(str(path),json.dumps(saved,allow_nan=False),budget_s=.05,must=False)
            self.last_save = now
        # Each premium's own swings from the two earlier sessions, carried to
        # now with exact turnover: the saved sum from the pivot to that close,
        # every whole session between, and today so far. Context for the page.
        carried = {}
        for k,v in active.items():
            if not expiry or not k.startswith(expiry+"|"):
                continue
            rows = []
            for day, between in ((a,()),(b,(self.closes[a].get(k),))):
                for kind,t,avg,qty,rank in self.option_swings.get(day,{}).get(k,()):
                    line = blend((avg,qty),*between,v)
                    if line is not None:
                        rows.append(dict(kind=kind,day=day,t=t,line=line,rank=rank))
            if rows:
                carried[k[len(expiry)+1:]] = rows
        return dict(day=self.day, made=now, previous=a, second=b, expiry=expiry,
                    future=future_lines, options=options, earlier=carried, exactLines=exact)

    def market_context(self, snap, stable, now, expiry):
        """One previously copied table. Leave stale or torn rows unrepresented."""
        from math import isfinite
        markets, depth, interest, terms = {}, {}, {}, {}
        # Missing fields on an older table mean no confirmed OI, even when LTP
        # and depth just refreshed. A field receipt is not an exchange event time.
        names = getattr(getattr(snap, "dtype", None), "names", None)
        has_oi_clock = names is None or "oi_recv_ns" in names
        for it in self.items:
            i,k,kind = it["id"],it["key"],it["kind"]
            if not stable[i] or kind not in ("spot","fut","sfut","opt","eq"):
                continue
            r=snap[i]
            if kind == "opt" and k.startswith("NIFTY|OPT|") and has_oi_clock:
                try:
                    oi_received = int(r["oi_recv_ns"]) / 1e9
                    oi = float(r["oi"])
                except (ValueError, TypeError, KeyError, OverflowError, IndexError):
                    pass
                else:
                    if (self.open <= oi_received <= now and now-oi_received <= 5
                            and isfinite(oi) and oi > 0 and oi.is_integer()):
                        name = str(int(it["strike"])) + "|" + it["rr"]
                        interest.setdefault(it["expiry"], {})[name] = [int(oi), oi_received]
            received=int(r["recv_ns"])/1e9
            px,stamp=float(r["ltp"]),not_ahead(float(r["ltt"]),received,now)
            if not (now>=received>=now-5 and isfinite(px) and px>0 and stamp>=self.open and 0<=now-stamp<=5):
                continue
            if kind=="opt":
                if not k.startswith("NIFTY|OPT|"):
                    continue
                name=str(int(it["strike"]))+"|"+it["rr"]
                bid,ask=float(r["bid"]),float(r["ask"])
                if 0<bid<=ask and isfinite(ask) and now-received<=3:
                    terms.setdefault(it["expiry"],{})[name]=[bid,ask,received]
                if it["expiry"]!=expiry:
                    continue
            else:
                name=k
                markets[name]=[px,stamp]
            ds=int(r["depth_ns"])/1e9
            if not 0 <= now-ds <= 3:
                continue
            bid,ask,ttq=float(r["bid"]),float(r["ask"]),float(r["ttq"])
            if not (0<bid<=ask and all(map(isfinite,(bid,ask,ttq))) and ttq>=0):
                continue
            def ladder(p,q,n,side):
                rows=[]
                for price,qty,orders in zip(r[p],r[q],r[n]):
                    if not all(isfinite(v) for v in (price,qty,orders)) or price<=0 or qty<=0 or orders<0:
                        break
                    if int(qty)!=qty or int(orders)!=orders or (rows and side*(price-rows[-1][0])<=0):
                        break
                    rows.append([float(price),int(qty),int(orders)])
                return rows
            buys,sells=ladder("bpx","bq","bo",-1),ladder("apx","aq","ao",1)
            if not buys or not sells or abs(buys[0][0]-bid)>.011 or abs(sells[0][0]-ask)>.011:
                continue
            for book,col in ((buys,"bqty"),(sells,"aqty")):
                limit=float(r[col])
                book[0][1]=min(book[0][1],int(limit)) if isfinite(limit) and limit>=1 else 0
            if not buys[0][1] or not sells[0][1]:
                continue
            depth[name]=dict(stamp=ds,received=received,volume=ttq,bids=buys,asks=sells)
            if kind == "opt" and k == f"NIFTY|OPT|{expiry}|{name}":
                # This independent observer cannot identify the held position.
                # Every validated front-week option ladder carries its registry
                # id. The consumer selects only the exact held contract.
                depth[name]["rowId"] = i
        return dict(markets=markets,depth=depth,oi=interest,oiClock="field",monthly=self.month,terms=terms)

    def sample(self, table):
        v = int(table.c("reg_version"))
        if v!=self.version:
            reg = read(config.INSTRUMENTS_JSON)
            if reg.get("version")!=v:
                return None
            self.items = reg["items"]
            self.version = v
            # Depth-room changes can update the registry while all option
            # identities remain stable. OptionSwings tracks token and expiry
            # per contract. Reconnects cut timing continuity, not completed bars.
        if int(table.c("feed_state"))!=2:
            self.swings.interrupt("feed not live")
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
            self.swings.interrupt("feed changed during the read")
            return None
        samples, marks, wide = {}, {}, {}
        obs = observations(self.items,snap,now,stable,samples,marks,opened=self.open,wide=wide)
        result = self.view(now,*obs,marks=marks)
        if result is not None:
            if obs[4] != self.month:
                marks.pop("FUT",None)
            result.update(marks=marks, generation=generation)
            result["swings"] = self._sample_swings(now-self.open,obs[3],generation,samples,wide)
            result["common"] = self.swings.common(int((now-self.open)//60),result["future"]["pivots"])
            try:
                result["context"] = self.market_context(snap,stable,now,obs[3])
            except (IndexError,TypeError,ValueError,KeyError,OverflowError):
                result["context"] = None
        return result
