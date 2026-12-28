"""Builds the patched copy of cmt_pair.py from cmt_pair.py.orig: the decay sentence on the expiry day. Words only."""
import io
s=io.open('cmt_pair.py.orig',encoding='utf8',newline='').read()
def sub(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
sub('''def _slots(f):
''','''def _decay(f):
    """Rupees a minute the held quantity loses to time while Nifty stands still. The engine's figure squeezes a whole calendar
    day into 375 trading minutes. That is about right while a night follows; on the option's last day no night is left, and 46
    recorded days (docs/195, agent 21) show it three to five times too large there. That day uses the calendar share, as
    cmt_hold and reach already do."""
    return _v(f, "theta_rs_min") * (375.0 / 1440.0 if f.get("zero_dte") else 1.0)


def _slots(f):
''')
sub('"decay": rs(abs(_v(f, "theta_rs_min")))','"decay": rs(abs(_decay(f)))')
sub('lambda f: _v(f, "theta_rs_min") <= -1,','lambda f: _decay(f) <= -1,')
io.open('new/cmt_pair.py','w',encoding='utf8',newline='').write(s);print('ok')
