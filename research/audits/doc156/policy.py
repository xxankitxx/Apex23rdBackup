"""Doc 155 experiments. Loaded only by an isolated Doc 156 replay or tests."""
import math
from apex.engine import conductor as C, paper, summit as S
from apex.engine.summit_entry import fresh, sweep
from apex.engine.summit_policy import ManagedSummit

# The empty set is a parity check against the real, same-pass Summit.
VARIANTS = {"reference": "", "lock": "L", "reentry": "R", "bounce": "B",
            "lock_reentry": "LR", "lock_bounce": "LB", "reentry_bounce": "RB",
            "combined": "LRB", "pressure": "P", "pressure_bounce": "PB"}
CHECKPOINTS = (15, 30)
MAX_AGE = 5.


def peer_count(ctx, sign):
    peers = ctx.get("summit_peers") or {}
    valid = [sign * peers[k] for k in ("bank", "fin", "basket")
             if peers.get(k) is not None and math.isfinite(peers[k])
             and (k != "basket" or (peers.get("coverage") or 0) >= .70)]
    return sum(x > 0 for x in valid), sum(x < 0 for x in valid)


def quote(ctx, key, qty, buy=False):
    """Price all original units or return an explicit gap. Never size down for depth."""
    o = (ctx.get("by_key") or {}).get(key)
    snap = ctx.get("entry_snap")
    if (qty <= 0 or snap is None or not fresh(o) or o.get("id") is None
            or (ctx.get("blackout") or {}).get("on") or ctx.get("risk_only")):
        return dict(issue="quote unavailable")
    i, now = o["id"], ctx["now_s"]
    top = o["ask" if buy else "bid"]
    received = int(snap["recv_ns"][i])
    if not 0 <= now - received*1e-9 <= MAX_AGE:
        return dict(issue="stale quote")
    n = float(snap["aqty" if buy else "bqty"][i])
    if math.isfinite(n) and n.is_integer() and n >= qty:
        return dict(px=top, available=int(n), remaining=int(n)-qty, recv_ns=received, method="top")
    ns = int(snap["depth_ns"][i])
    if not 0 <= now-ns*1e-9 <= MAX_AGE:
        return dict(issue="stale depth")
    px = sweep(snap, i, qty, buy, top)
    if px is None:
        return dict(issue="insufficient or misaligned depth")
    # Count only valid, ordered levels up to the level used in the sweep.
    size = 0
    for amount in snap["aq" if buy else "bq"][i][:5]:
        size += int(amount)
        if size >= qty:
            break
    return dict(px=px, available=size, remaining=size-qty, recv_ns=received,
                depth_ns=ns, method="sweep")


def confirmation(ctx, key):
    """15/60s matched spreads and directional future changes, as known at the trigger."""
    now = ctx["now_s"]
    tape = ctx.get("entry_tape")
    o = ctx.get("by_key", {}).get(key)
    if (not fresh(o) or tape is None or o.get("rr") not in ("CE", "PE")
            or (ctx.get("blackout") or {}).get("on") or ctx.get("risk_only")):
        return None
    side = 1 if o["rr"] == "CE" else -1
    mate = key.rsplit("|", 1)[0] + ("|PE" if side == 1 else "|CE")
    other = ctx["by_key"].get(mate)
    if not fresh(other):
        return None
    from apex.engine.summit_entry import frame
    snap, fid = ctx.get("entry_snap"), ctx.get("entry_fid")
    if snap is None or fid is None:
        return None
    # Do not use the start-of-second quote for the current observations.
    live = frame(dict(ctx, options=()), snap, fid)
    if live is None:
        return None
    backing, against = peer_count(ctx, side)
    facts = dict(backing=backing, against=against)
    for lag in (15, 60):
        h = tape.frames.get(int(now)-lag)
        if (h is None or h.t > now or abs(now-h.t-lag) > 1
                or key not in h.quotes or mate not in h.quotes):
            return None
        facts[str(lag)] = dict(at=h.t, own=o["bid"] - h.quotes[key][1],
                               sold=o["ask"] - h.quotes[key][0],
                               opposite=other["bid"] - h.quotes[mate][1],
                               cover=other["ask"] - h.quotes[mate][0],
                               push=side * (live.future-h.future))
    return facts


def reentry_ok(ctx, pe, facts):
    # The frozen noise_brk emits a BUY only on a new crossing of its noise
    # band. Insist on the current source trigger, never a held or queued signal.
    return bool(facts and pe.get("t") == ctx["now_s"] and not pe.get("filled")
                and "NOISE BREAK" in (pe.get("why") or "").upper()
                and facts["backing"] >= 2
                and all(facts[k]["own"] > 0 and facts[k]["cover"] < 0
                        and facts[k]["push"] > 0 for k in ("15","60")))


def vulnerable(facts):
    return bool(facts and facts["against"] >= 2 and facts["15"]["own"] > 0
                and facts["60"]["sold"] < 0 and facts["60"]["push"] < 0
                and facts["60"]["opposite"] > 0)


class Candidate(ManagedSummit):
    """A private all-in account. Source books and the frozen primary never see it."""
    def __init__(self, day, order, name, flags):
        C.AdaptiveConductor.__init__(self, day, order, "summit", name, log_dir="")
        self.flags = flags
        self.features = frozenset({"pressure"} if "P" in flags else ())
        self.audit = []
        self.bounces = {}
        self.reentries = set()
        self.faults = []

    def note(self, ctx, event, **fields):
        self.audit.append(dict(t=ctx["now_s"], event=event, **fields))

    def _log(self, ctx, event, **kw):
        if event in ("integrity", "adjustment", "register_error") or "could not be run" in str(kw.get("why")):
            self.faults.append((event,str(kw.get("why"))))
        if event in ("pressure_expired","pressure_unfilled","opposing_turn","unaffordable"):
            self.note(ctx,event,**kw)
        super()._log(ctx,event,**kw)

    def _summit_admit(self, m, pe, cb, books, ctx):
        denial = super()._summit_admit(m, pe, cb, books, ctx)
        src, key = m["book"], pe["key"]
        if ("R" in self.flags and src == S.BRK and denial
                and denial.startswith("summit: Breakout back into a contract at ")):
            facts = confirmation(ctx,key)
            ok = reentry_ok(ctx,pe,facts)
            other = None
            if ok:
                # Parent has already checked regime, eligibility, pool and guards.
                # Rerun every Summit rule except cheaper, including later rules.
                env = S.LiveEnv(ctx, books, key, self.day)
                o = ctx["by_key"][key]
                rules = S.rules_for(self.policy, self.day)
                assert "cheaper" in rules
                other = S.refuse(src, o["rr"], o["strike"], ctx["now_s"],
                                 [t for t in cb.trades if not t.get("adjustment")], env,
                                 tuple(r for r in rules if r != "cheaper"), {})
                if other is None:
                    self.reentries.add((key,pe["t"]))
            self.note(ctx,"cheaper",key=key,facts=facts,allowed=ok and other is None,
                      other_refusal=other,original=denial)
            return None if ok and other is None else denial
        if not denial and "B" in self.flags and src == S.LEAD and pe["t"] == ctx["now_s"]:
            self.bounces[key,pe["t"]] = confirmation(ctx,key)
        return denial

    def _open(self, cb, spos, ctx, own):
        pos = super()._open(cb,spos,ctx,own)
        if pos is None:
            return None
        k = pos["key"],own["t"]
        if pos["src"] == S.BRK and k in self.reentries:
            pos["exception156"] = True
        lock = "L" in self.flags and pos["src"] == S.ORB
        bounce = ("B" in self.flags and pos["src"] == S.LEAD
                  and " pb " in (" "+(pos.get("why") or "").lower()+" "))
        if not (lock or bounce):
            return pos
        facts = self.bounces.get(k) if bounce else None
        basis = quote(ctx,pos["key"],pos["qty"],True)
        tag = "lock" if lock else "bounce"
        self.note(ctx,"basis",key=pos["key"],purpose=tag,qty=pos["qty"],buy=basis,
                  facts=facts,qualified=lock or vulnerable(facts))
        if "px" in basis and (lock or vulnerable(facts)):
            pos["study156"] = dict(kind=tag,buy=basis["px"],peak=0.,misses=0,readings=[])
        return pos

    def _follow(self,cb,books,ctx):
        state = cb.pos.get("study156")
        if not state or state["kind"]!="lock":
            return super()._follow(cb,books,ctx)
        # Replace only the position's original 18/10 LTP lock. Keep spot stops,
        # the hard premium stop, pending exits, risk handling and flattening.
        if ctx.get("risk_only"):
            return None
        original = cb.p
        try:
            params = books[S.ORB].p
            assert (params["lock_pct"],params["lock_trail_pct"]) == (18.,10.)
            cb.p = dict(params,lock_pct=0.,lock_trail_pct=0.)
            closed = paper.check_exit(cb,ctx)
        finally:
            cb.p = original
        if closed:
            return self._record(cb,ctx,closed)

    def _own_exit(self,cb,books,ctx,held_by):
        base = super()._own_exit(cb,books,ctx,held_by)
        if base or not cb.pos:
            return base
        p = cb.pos
        st = p.get("study156")
        if (not st or st.get("disabled") or p.get("unresolved") or p.get("pending")
                or ctx.get("risk_only") or (ctx.get("blackout") or {}).get("on")):
            return
        now, key = ctx["now_s"],p["key"]
        elapsed = now-p["t_in"]
        pending = st.get("signal")
        kind = st["kind"]
        if pending is not None:
            if now-pending > 5:
                self.note(ctx,"expired",key=key,kind=kind,signal=pending)
                st.pop("signal")
                if kind=="bounce":
                    st["disabled"]=True
                return
            if now-pending < 1:
                return
            sell = quote(ctx,key,p["qty"])
            # A quote already present when the exit was requested cannot fill it.
            if ("px" not in sell or now-ctx["by_key"][key]["age"] < pending+1
                    or sell["recv_ns"]/1e9 < pending+1
                    or sell.get("depth_ns",sell["recv_ns"])/1e9 < pending+1):
                st["misses"]+=1
                return
            self.note(ctx,"filled",key=key,kind=kind,signal=pending,sell=sell,qty=p["qty"])
            p["exit_fill_delay_s"]=now-pending
            p["exit_trigger_px"]=st["signal_px"]
            trade=paper.close_trade(cb,ctx,sell["px"],"D156 "+kind,ctx["by_key"][key])
            return self._record(cb,ctx,trade)
        if kind=="bounce":
            due=CHECKPOINTS[len(st["readings"])]
            if elapsed<due:
                return
            if elapsed>due+1:
                st["disabled"]=True
                self.note(ctx,"missed_checkpoint",key=key,due=due)
                return
        sell=quote(ctx,key,p["qty"])
        if "px" not in sell:
            st["misses"]+=1
            if st["misses"]==1:
                self.note(ctx,"missing_bid",key=key,kind=kind,issue=sell["issue"])
            return
        px=sell["px"]
        if kind=="lock":
            if px>st["peak"]:
                st.update(peak=px,peak_t=now,peak_size=sell["available"])
            if not st.get("armed") and px>=1.18*st["buy"]:
                st["armed"]=now
                self.note(ctx,"armed",key=key,buy=st["buy"],sell=sell)
            if not st.get("armed") or px>round(.9*st["peak"],2):
                return
        else:
            backing,against=peer_count(ctx,p["dir"])
            rd=dict(t=now,lag=due,px=px,buy=st["buy"],backing=backing,against=against)
            st["readings"].append(rd)
            self.note(ctx,"checkpoint",key=key,**{k:v for k,v in rd.items() if k!="t"})
            if px>=st["buy"] or against<2:
                st["disabled"]=True
                return
            if len(st["readings"])<len(CHECKPOINTS):
                return
        st.update(signal=now,signal_px=px)
        self.note(ctx,"signal",key=key,kind=kind,buy=st["buy"],sell=sell,peak=st["peak"])
