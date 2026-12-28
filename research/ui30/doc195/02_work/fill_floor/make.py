import difflib,pathlib
D=pathlib.Path('research/ui30/doc195/02_work/fill_floor'); t=(D/'truefill.py'); s=open(t,encoding='utf-8',newline='').read(); c=(D/'config.py'); k=open(c,encoding='utf-8',newline='').read(); NL='\r\n'; s0,k0=s,k
def sub(s,a,b):
    assert s.count(a)==1,(s.count(a),a[:60]); return s.replace(a,b)
s=sub(s,'''def _note(why, text):''','''def _floor(signal, px, day):
    """The price to book for a purchase: the source's own print when it is above the offer. The feed repeats the old bid
    and ask in every price-only packet, so an offer the print has already passed is an old one (docs/195 check)."""
    return signal if str(day) >= config.FILL_FLOOR_FROM and finite(signal) and signal > px else px


def _note(why, text):''')
s=sub(s,'''            q, px, fee = order
            return int(q), float(px), float(fee), SWEEP
''','''            q, px, fee = order
            paid = _floor(signal, px, day)
            if paid == px:
                return int(q), float(px), float(fee), SWEEP
            q = _afford(cash, paid, day)
            return (q, paid, fees(q, q * paid, True, day), SWEEP) if q else None
''')
s=sub(s,'''    px, basis = (float(quote["ask"]), TOUCH) if usable else (signal, LTP)''','''    px, basis = (_floor(signal, float(quote["ask"]), day), TOUCH) if usable else (signal, LTP)''')
k=sub(k,*[x.replace('\n',NL) for x in ('''TRUE_FILLS_FROM = "2026-12-23"
''','''TRUE_FILLS_FROM = "2026-12-23"
# 25 Dec (docs/195 check): in half of the purchases checked the ask on the screen was from before the signal. From this
# session an account pays its book's last print when that print is above the offer. Off until the owner says so. It
# changes the account's money and quantity, never a signal or an exit.
FILL_FLOOR_FROM = "9999-12-31"
''')])
t.write_text(s,encoding='utf-8',newline=''); c.write_text(k,encoding='utf-8',newline='')
def d(a,b,f): return ''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),'a/'+f,'b/'+f))
p=d(s0,s,'apex/engine/truefill.py')+d(k0,k,'apex/config.py'); (D/'fill_floor.patch').write_text(p,encoding='utf-8',newline=''); print(p.encode('ascii','replace').decode().replace(chr(13),''))
