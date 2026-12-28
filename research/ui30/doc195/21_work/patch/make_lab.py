"""Builds the patched copy of forecast_lab/core.py from core.py.orig. Two changes, both display only."""
import io
s=io.open('core.py.orig',encoding='utf8',newline='').read();assert s.count('\r\n')==s.count('\n')
def sub(a,b):
    global s
    a,b=a.replace('\n','\r\n'),b.replace('\n','\r\n');assert s.count(a)==1,(s.count(a),a[:90]);s=s.replace(a,b)
sub('''        Fs = greeks.synthetic_forward(K, mid[:, 0], mid[:, 1], F)
        if not Fs or not np.isfinite(Fs):
''','''        Fs = greeks.synthetic_forward(K, mid[:, 0], mid[:, 1], F)
        if Fs == F:
            # It gave the future back: parity stood more than 150 points away. A month's future can really stand that far above
            # an expiring week's options (8 Dec 2026: 57 % of the day, and volatilities of 126 to 286 % were read from it). When
            # the strikes agree with each other the options are right; quotes that disagree still fall back to the future.
            own = np.sort((K + mid[:, 0] - mid[:, 1])[np.isfinite(mid).all(1)])
            if len(own) >= 5 and own[-2] - own[1] <= PARITY_AGREE:
                Fs = greeks.synthetic_forward(K, mid[:, 0], mid[:, 1], float(np.median(own)))
        if not Fs or not np.isfinite(Fs):
''')
sub('''FRESH_S = 15.0                              # an option quote older than this is not used
''','''FRESH_S = 15.0                              # an option quote older than this is not used
PARITY_AGREE = 30.0                         # Nifty points: strikes this close name one forward (46 days: 99.9 of 100 under 10)
''')
sub('''            if full:                                             # what if the future moves by ... within ...: the bid then
''','''            if full:                                             # what if the future moves by ... within ...: the bid then
                # The volatility is kept as it is: on 46 recorded days the learned drift and response made this table worse
                # (docs/195, agent 21: average error Rs 1.99 a unit with them, 1.64 without; December 2.24 and 1.54).
''')
sub('''                    vals = (b76(c["Fs"] + dm, K, Th0, np.maximum(iv0 + iv_drift * h + beta * dm, 0.01), call) + anchor - hs0).tolist()
''','''                    vals = (b76(c["Fs"] + dm, K, Th0, iv0, call) + anchor - hs0).tolist()
''')
io.open('new/core.py','w',encoding='utf8',newline='').write(s);print('ok')
