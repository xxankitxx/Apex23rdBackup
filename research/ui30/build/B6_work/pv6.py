# one time: the sample's account sells by its rules, and the empty panels get their data
P="D:/ApexOptions/apex/preview_server.py"
s=open(P,encoding="utf-8",newline="").read(); assert "\r" not in s
def cut(a,b,new):
    global s
    i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)

# ---- the account
cut("class Account:","    def book(self, open_):",'''class Account:
    """The account's day: trades of the two live books, each sold as its book's rules would (target, stop or the hold clock). The
    Pullback's call of 10:14:31 is on when the page opens; six minutes after each sale the next one is bought."""

    def __init__(self, m):
        from apex.engine.truefill import fees
        self.m, self._fees, self.deals = m, fees, []
        self._deal(1092, 25300, "CE", "apex_edge")
        self._deal(2766, 25350, "PE", "spot_orb45")
        self._deal(BUY_AT, 25350, "CE", "apex_edge")

    def clock(self, i):
        s = OPEN_AT + int(i)
        return f"{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}"

    def at(self, i):
        """(the deal that is on or None, the closed trades newest first, the cash) at second i"""
        while (n := self.deals[-1]["sold"] + PAUSE) <= min(i, LAST_BUY):
            self._deal(n, int(round(self.m.F[n] / STEP)) * STEP, "CE", "apex_edge")
        done = [d for d in self.deals if d["sold"] <= i]
        return (next((d for d in self.deals if d["buy"] < i < d["sold"]), None), [d["row"] for d in done[::-1]],
                done[-1]["row"]["capital_after"] if done else 100000.0)

    def _deal(self, i, k, rr, src):
        """buy at second i, then walk the made-up prices to the rule that would have sold"""
        m, p, day = self.m, config.VARIANTS[src], self.m.day
        cash, o, up = self.deals[-1]["row"]["capital_after"] if self.deals else 100000.0, m.options(i)[(k, rr)], 1 if rr == "CE" else -1
        paid, entry, t = o["ask"], _r5(o["ask"] + 0.25), m.t0 + i + 0.41837
        lots = int((cash - 200) // (paid * LOT))
        q, flat = lots * LOT, min(tuple(config.flatten_at(datetime.datetime.fromtimestamp(t, config.IST))), tuple(p.get("pb_flatten") or (23, 59)))
        target, stop, clock = p.get("prem_tgt"), p.get("prem_stop") or p.get("prem_hard_stop"), p.get("max_hold_s") or 660
        own = bool(target)                                       # the Pullback: a premium target and stop; the Breakout: Nifty levels
        pos = dict(
            key=m.key(k, rr), id=m.ids[m.key(k, rr)], strike=k, rr=rr, expiry=m.exp, lots=lots, qty=q, slices=1, entry=entry,
            entry_bid=o["bid"], entry_ask=o["ask"], t_in=t, time_in=self.clock(i), dir=up, fut_in=_r5(m.F[i]), spot_in=_r5(m.spot[i]),
            delta_in=round(o["delta"], 3), iv_in=round(100 * o["iv"], 2), why="spot turned up from the pullback", ep_type="SPOT-PULLBACK",
            regime="TREND", phase_in="CTS", gap=False, trigger_t=t - 0.496, trigger_time=self.clock(i), trigger_ltp=o["ltp"], fill_delay_s=0.5,
            fill_slip=0.25, src=src, rule=None, standing="full", tier=1, true_fill=True, fill_entry=paid, fill_in="sweep", fill_in_why=None,
            fill_in_age=0.18, buy_fee=round(self._fees(q, paid * q, True, day), 2), plan_day=day, exit_plan="source", source_instance=src,
            funded=None, mark_stale=False, on_spot=not own, premium_stop_pct=stop if own else None, premium_target_pct=target, stop_spot=None,
            target_spot=None, d_star=None, hard_stop_pct=None if own else stop, lock_pct=p.get("lock_pct"), lock_trail_pct=p.get("lock_trail_pct"),
            time_exit="%02d:%02d" % flat, max_hold_s=p.get("max_hold_s"),
            pb=dict(origin=_r5(m.spot[360]), ext_px=_r5(m.spot[3060]), rng=round(float(m.spot[3060] - m.spot[360]), 2)),
            lv_ahead=[[25379.5, "day high"], [25400.0, "25400"]])
        pos["conviction"] = self._card(pos, i)
        j, why = i + 30, None
        while why is None:
            j += 1
            ret = 100.0 * (float(m.price(k, rr, j)) / entry - 1.0)
            why = (f"TARGET (premium +{ret:.1f} %)" if target and ret >= target else f"STOP (premium {ret:.1f} %)" if ret <= -stop
                   else "TIME (hold clock)" if j - i >= clock else None)
        x = m.options(j)[(k, rr)]
        exit_, sell = x["ltp"], self._fees(q, x["bid"] * q, False, day)
        net = round((x["bid"] - paid) * q - pos["buy_fee"] - sell, 2)
        row = dict(
            time_in=self.clock(i), time_out=self.clock(j), t_in=t, trigger_t=t - 0.496, t_out=m.t0 + j + 0.4, exit_trigger_t=m.t0 + j - 0.6,
            key=pos["key"], adjustment=None, rr=rr, strike=k, lots=lots, qty=q, entry=entry, exit=exit_, pnl_pts=round(exit_ - entry, 2),
            pnl_rs=round((exit_ - entry) * q, 2), reason=why, capital_after=round(cash + net, 2), ep_type="SPOT-PULLBACK" if own else "ORB",
            spot_in=pos["spot_in"], best_spot=_r5(m.spot[i:j].max() if up > 0 else m.spot[i:j].min()), hold_s=float(j - i),
            ret_pct=round(100.0 * (exit_ / entry - 1.0), 2), entry_bid=o["bid"], entry_ask=o["ask"], exit_bid=x["bid"], src=src, lock_armed=None,
            fill_delay_s=0.5, fill_slip=0.25, true_fill=True, fill_entry=paid, fill_exit=x["bid"], fill_in="sweep", fill_out="sweep",
            buy_fee=pos["buy_fee"], fees_rs=round(pos["buy_fee"] + sell, 2), net_rs=net, unpriced=False, conviction=None)
        self.deals.append(dict(buy=i, sold=j, pos=pos, row=row, seen={}))

    def _card(self, p, i):
        """the reach card at the entry, from the real module"""
        try:
            from apex.engine.trade_conviction import compute_trade_conviction
            m = self.m
            book = NS(name=p["src"], pos=None, p=config.VARIANTS[p["src"]], ctl={"pb_trade": {"rng": p["pb"]["rng"], "f": 0.6}, "ep_type": "SPOT-PULLBACK"})
            ctx = {"spot": p["spot_in"], "fut": p["fut_in"], "regime": {"state": "TREND_EXPANSION"}, "spot_hi": float(m.spot[:i].max()),
                   "spot_lo": float(m.spot[:i].min()), "pb_trade": {"rng": p["pb"]["rng"]}, "edge": {"v_min30": 64.0},
                   "now_dt": datetime.datetime.fromtimestamp(p["t_in"], config.IST), "now_s": p["t_in"], "pb": {"ext_t": m.t0 + 3060.0},
                   "pressure": {"fut_ofi": 0.4, "bid_depth": 60.0, "ask_depth": 40.0}, "advisors": []}
            opt = {"key": p["key"], "id": p["id"], "strike": p["strike"], "rr": p["rr"], "expiry": p["expiry"], "ltp": p["entry"],
                   "bid": p["entry_bid"], "ask": p["entry_ask"], "delta": p["delta_in"], "gamma": 0.0013, "theta_min": -0.05, "iv": p["iv_in"],
                   "entry": p["entry"]}
            return compute_trade_conviction(ctx, opt, book, f"{p['rr']} pullback")
        except Exception:
            return None

    def held(self, deal, i):
        """the open trade as it stands at second i"""
        m, p, seen = self.m, dict(deal["pos"]), deal["seen"]
        o, e, buy = m.options(i)[(p["strike"], p["rr"])], p["entry"], deal["buy"]
        for j in range(max(seen, default=buy - 15) + 15, int(i) + 1, 15):              # its price every 15 s since the purchase
            seen[j] = float(m.price(p["strike"], p["rr"], j))
        path = [x for j, x in seen.items() if j <= i] + [o["mid"]]
        last, best = o["ltp"], max(_r5(max(path)), o["ltp"])
        g = 100.0 * (last / e - 1.0)
        p.update(last=last, pnl_pts=round(last - e, 2), pnl_rs=round((last - e) * p["qty"]), ret_pct=round(g, 2), best_prem=best,
                 peak_pts=round(best - e, 2), worst_pts=round(min(path) - e, 2), hold_s=int(i - buy), fut_now=_r5(m.F[int(i)]),
                 spot_now=_r5(m.spot[int(i)]), g=dict(iv=round(100 * o["iv"], 2), delta=round(o["delta"], 3), theta_min=round(o["theta"], 4),
                                                      vega=round(o["vega"], 2), gamma=round(o["gamma"], 5)))
        try:
            from apex.engine import winchance
            from apex.engine.trade_conviction import get_live_holding_status
            p["live_status"] = get_live_holding_status(p, last)
            p["win_chance"] = winchance.chance(winchance.load(), p["src"], 100.0 * (o["bid"] / e - 1.0), max(1.0, float(i - buy)))
        except Exception:
            pass
        return p

    def events(self, i):
        """the event tape, newest first, in the engine's words"""
        out, how = [], "the whole order through the visible order book"
        for d in self.deals:
            p, x = d["pos"], d["row"]
            if d["buy"] < i:
                out.append(dict(t=p["time_in"], k="ENTRY", x=f"BUY {p['lots']} lots NIFTY {p['strike']} {p['rr']} ({p['expiry']}) @ {p['entry']:.2f} · {p['why']} · "
                                                             f"via {p['src']} · account paid {p['fill_entry']:.2f} ({how})"))
            if d["sold"] <= i:
                n = x["net_rs"]
                out.append(dict(t=x["time_out"], k="EXIT", x=f"{x['rr']} {x['strike']} {x['lots']} lots · {x['entry']:.2f} → {x['exit']:.2f} = {x['pnl_pts']:+.2f} pts / "
                                f"₹{x['pnl_rs']:+,.0f} (rule price, before charges) · {x['reason']} · via {x['src']} · account after charges "
                                f"₹{'-' if n < 0 else '+'}{abs(n):,.2f} ({how}) · capital ₹{x['capital_after']:,.0f}"))
        return out[::-1]

    def remarks(self, deal, i):
        """remarks on the held trade, one every two and a half minutes: what the made-up prices did, in engine/commentary.py's shape"""
        p, m, items = deal["pos"], self.m, []
        up, side, buy = p["dir"], "call" if p["rr"] == "CE" else "put", deal["buy"]
        for n, j in enumerate(range(buy + 4, int(i) + 1, 150)):
            r, d = 100.0 * (float(m.price(p["strike"], p["rr"], j)) / p["entry"] - 1.0), up * float(m.spot[j] - m.spot[buy])
            pull = {s: up * m.stocks[s][0] * float(m.stock(s, j) / m.stock(s, buy) - 1.0) for s in m.top}
            order, tone, slots = sorted(pull, key=pull.get), "confidence" if r > 1 else "caution" if r < -1 else "information", {}
            if n == 0:
                kind, tone, text = "entry", "information", (f"Bought the {p['strike']} {side}. It sells at a gain of {p['premium_target_pct']:.0f} %, a loss of "
                                                            f"{p['premium_stop_pct']:.0f} % or after {p['max_hold_s'] // 60} minutes.")
            elif n % 2:
                kind, text = "pace", f"Nifty is {abs(d):.0f} points {'with' if d > 0 else 'against'} this trade since the purchase. The option is {r:+.1f} %."
            else:
                a, b, c = order[-1], order[-2], order[0]
                kind, slots = "stocks", {"stocks": {a: "helping", b: "helping", c: "hurting" if pull[c] < 0 else "helping"}}
                text = f"{a} and {b} help this trade most. " + (f"{c} works against it." if pull[c] < 0 else f"{c} helps it least.")
            items.append(dict(t=m.t0 + j, time=self.clock(j), kind=kind, tone=tone, text=text, score=0.5, key=f"sample_{kind}", n=n, slots=slots))
        return dict(trade_id=f"{p['key']}|{p['time_in']}", verdict=None, items=items[::-1], review=None, entry_card=None, review_card=None, n_today=len(items), eval_ms=1)

''')
sub('''    def book(self, open_):
        from apex.engine import paper
        ts, net = self.trades, sum(t["net_rs"] for t in self.trades)
        rs = sum(t["pnl_rs"] for t in ts)
        acct = dict(paper._account_totals(ts) or {}, open_rs=100000.0, close_rs=self.cash, day_rs=round(net, 2), residual_rs=0.0, reconciled=True)''',
'''    def book(self, open_, ts, cash):
        from apex.engine import paper
        net, rs = sum(t["net_rs"] for t in ts), sum(t["pnl_rs"] for t in ts)
        acct = dict(paper._account_totals(ts) or {}, open_rs=100000.0, close_rs=cash, day_rs=round(net, 2), residual_rs=0.0, reconciled=True)''')
sub('''pnl_rs=round(rs), capital=round(self.cash),''','''pnl_rs=round(rs), capital=round(cash),''')
sub('''open=open_, acct=acct, capital_exact=self.cash, funded_cash=None)''','''open=open_, acct=acct, capital_exact=cash, funded_cash=None)''')
sub('''STEP = 50

''','''STEP = 50
PAUSE, LAST_BUY = 360, 19800                 # six minutes between a sale and the next purchase; none after 14:45

''')

# ---- the state
sub('''        i = int(t - m.t0)
        held = i > BUY_AT
''','''        i = int(t - m.t0)
        deal, trades, cash = a.at(i)
''')
sub('''        pos = a.held(i) if held else None
''','''        pos = a.held(deal, i) if deal else None
''')
sub('''packet_errors=0, on_battery=False)''','''packet_errors=0, on_battery=None)''')
sub('''conductor=self._conductor(pos, i)''','''conductor=self._conductor(pos, i, trades, cash)''')
sub('''quant=None, ledger=None, commentary=None,''','''quant=None, ledger=None, commentary=a.remarks(deal, i) if deal else None,''')
sub('''book=a.book(held), pos=pos,
            pos_pending=None, trades=a.trades, events=[],''','''book=a.book(bool(deal), trades, cash), pos=pos,
            pos_pending=None, trades=trades, events=a.events(i),''')
sub('''variants=self._variants(i), voice=self._say(s, pos, t, i, q))
        return dict(s, **self._kept)''','''variants=self._variants(i, s["book"]), voice=self._say(s, pos, t, i, q))
            self._holding = bool(deal)
        return dict(s, **self._kept)''')
sub('''        if full or not self._kept:
''','''        if full or not self._kept or self._holding != bool(deal):
''')

# ---- the accounts' row
sub('''    def _conductor(self, pos, i):
''','''    def _accounts(self, pos, trades, cash):
        """one line for each paper account the page lists: the live pair and its shadows (made-up results)"""
        from apex.engine import truefill
        rows = []
        for n in config.panel_books(self.m.day):
            x = self.a.book(bool(pos), trades, cash) if n == "conductor" else self._shadow(n, bool(pos))
            legs = truefill.legs(trades) if n == "conductor" else dict(sweep=2 * x["trades"], touch=0, ltp=0)
            net = round(x["acct"]["close_rs"] - 100000.0, 2)
            rows.append(dict(book=n, label=config.PAIR_LABELS.get(n, n), active=True, fault_at=None, policy="pair", activity={}, trades=x["trades"], funded_net=None,
                             funded_missing=None, funded_qty=None, accounting=None, fills=legs, true_fills=True, depth_priced=0, depth_net=None, holding=x["open"],
                             pending=False, basis="net_order_book", estimated=False, open_fill_in="sweep" if x["open"] else None, acct=x["acct"], capital_change=net, gross=net))
        return rows

    def _shadow(self, n, open_):
        """a shadow account's made-up day"""
        j = [x for x in config.VARIANTS if x.startswith("conductor")].index(n)
        net, tr = round(100000.0 * (0.11 - 0.017 * (j % 13)), 2), 2 + j % 3
        w = max(0, min(tr, int(tr * (0.35 + 0.5 * (net > 0)) + 0.5)))
        acct = dict(trades=tr, wins=w, losses=tr - w, flat=0, unknown=0, net_rs=net, ref_rs=net + 400, fees_rs=400.0, legs=dict(sweep=2 * tr, touch=0, ltp=0), incomplete=0,
                    estimated=False, unpriced=0, rule_gain_cash_loss=0, rule_loss_cash_gain=0, adj_n=0, adj_rs=0, legacy_n=0, legacy_rs=0, open_rs=100000.0,
                    close_rs=100000.0 + net, day_rs=net, residual_rs=0, reconciled=True)
        return dict(name=n, trades=tr, wins=w, pnl_pts=round(net / 700, 2), pnl_rs=round(net + 400), capital=round(100000 + net), win_rate=round(100 * w / tr),
                    open=open_ and j % 3 == 0, acct=acct)

    def _conductor(self, pos, i, trades, cash):
''')
sub('''        return dict(inputs=None, features=[], policy="pair", fault=None, members=members, reason="flat: no eligible trigger", asof="", parallel=[], alignment=al,''',
'''        inputs = dict(peers=["Bank Nifty", "heavyweights"], tape=True, activity=None, turn_busy=False, turn_held_s=None, history_s=3600, required_s=1260, paused=False)
        return dict(inputs=inputs, features=[], policy="pair", fault=None, members=members, reason="flat: no eligible trigger", asof="",
                    parallel=self._accounts(pos, trades, cash), alignment=al,''')
cut('''    def _variants(self, i):''','''        for n, b in self.books(i).items():
            pts =''','''    def _variants(self, i, mine):
        """the live account and its shadows with made-up results, and the books that are holding"""
        out = [mine if n == "conductor" else self._shadow(n, mine["open"]) for n in config.VARIANTS if n.startswith("conductor")]
''')

# ---- the voice while nothing is held: the two books are asked what they wait for, as the engine does
sub('''            self._book = NS(pos=None, trades=[], capital=self.a.cash, ctl={}, day=m.day)
''','''            self._book = NS(pos=None, trades=[], capital=100000.0, ctl={}, day=m.day)
            from apex.engine.impulse import ImpulseWindow
            self._impulse = [ImpulseWindow(config.PB_WINDOW_S), 0]
''')
sub('''        self._book.trades = [x for x in self.a.trades[::-1]]
        self._book.pos = pos
''','''        self._book.trades, self._book.pos, self._book.capital = s["trades"][::-1], pos, s["book"]["capital_exact"]
        w, done = self._impulse
        for j in range(done, i + 1):
            w.add(m.t0 + j, m.spot[j])
        self._impulse[1] = i + 1
        two = {b: NS(name=b, p=config.VARIANTS[b], pos=None, ctl={"orb_done": [-1]} if b == "spot_orb45" else {}, trades=[], capital=100000.0, last_exit_s=None)
               for b in config.PAIR_BOOKS}
        first = m.spot[:config.OR_WINDOW_S]
        day = dict(or_hi=_r5(first.max()), or_lo=_r5(first.min()), or_done=True, or_late=False, hi=s["spot_range"]["hi"], lo=s["spot_range"]["lo"], t0=m.t0)
''')
sub('''        eng = NS(books={"conductor": self._book},''','''        eng = NS(books={"conductor": self._book, **two},''')
sub('''        ctx = dict(now_s=t, now_dt=datetime.datetime.fromtimestamp(t, config.IST), by_key=by, spot=s["spot"], fut=s["fut"], blackout={"on": False}, w0=m.exp, day={}, pb={})''',
'''        ctx = dict(now_s=t, now_dt=datetime.datetime.fromtimestamp(t, config.IST), by_key=by, spot=s["spot"], fut=s["fut"], blackout={"on": False}, w0=m.exp, day=day,
                   pb=w.view(t), spot_age=0.1, spot_hi=s["spot_range"]["hi"], spot_lo=s["spot_range"]["lo"], domino=s["domino"], episode=s["episode"], advisors={})''')

# ---- the side files
sub('''        money = self._money(i)
        if i > BUY_AT:
            out["agree"] = self._agreement(t, i)
            out["trade_card"] = self._tradecard(t, i, money)
        else:
            out["agree"], out["trade_card"] = {"ok": True, "day": m.day, "t": self.a.clock(i), "trade": None, "made": t}, {"ok": True, "held": False, "made": t}
''','''        money = self._money(i)
        deal, trades, _ = self.a.at(i)
        out["agree"] = self._agreement(t, i, deal, trades)
        out["trade_card"] = self._tradecard(t, i, money, deal, trades) if deal else {"ok": True, "held": False, "made": t}
''')
sub('''    def _agreement(self, t, i):
''','''    def _agreement(self, t, i, deal, trades):
''')
sub('''        bk["conductor"] = NS(pos=self.a.pos, trades=self.a.trades[::-1])
''','''        bk["conductor"] = NS(pos=deal and deal["pos"], trades=trades[::-1])
''')
sub('''    def _tradecard(self, t, i, money):
''','''    def _tradecard(self, t, i, money, deal, trades):
''')
sub('''        p, o = self.a.pos, self.m.options(i)[(self.a.pos["strike"], self.a.pos["rr"])]
        gain = 100.0 * (o["bid"] / p["entry"] - 1.0)
        rows = [dict(key="apex_edge", pnl_pct=sum(x["ret_pct"] for x in self.a.trades if x["src"] == "apex_edge"), trades=1, lost=0, won=1, is_account=True,
                     pos=dict(side="CE", since=p["time_in"], held_min=(i - BUY_AT) / 60.0, open_pnl_pct=round(gain, 1)))]
''','''        p, buy = deal["pos"], deal["buy"]
        o = self.m.options(i)[(p["strike"], p["rr"])]
        gain, own = 100.0 * (o["bid"] / p["entry"] - 1.0), [x for x in trades if x["src"] == p["src"]]
        won = sum(1 for x in own if x["net_rs"] > 0)
        rows = [dict(key=p["src"], pnl_pct=round(sum(x["ret_pct"] for x in own), 1), trades=len(own), lost=len(own) - won, won=won, is_account=True,
                     pos=dict(side=p["rr"], since=p["time_in"], held_min=(i - buy) / 60.0, open_pnl_pct=round(gain, 1)))]
''')
sub('''winchance.chance(winchance.load(), p["src"], gain, float(i - BUY_AT)), gain, float(i - BUY_AT),
                               BUY_AT // 60 - 1,''','''winchance.chance(winchance.load(), p["src"], gain, float(i - buy)), gain, float(i - buy),
                               buy // 60 - 1,''')
open(P,"w",encoding="utf-8",newline="").write(s); print("ok",len(s))
