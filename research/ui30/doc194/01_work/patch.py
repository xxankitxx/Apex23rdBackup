import pathlib
b=pathlib.Path(__file__).parent/'fix/apex/static'
def sub(f,pairs,crlf):
    p=b/f; s=p.read_bytes().decode('utf8')
    for a,c in pairs:
        if crlf: a=a.replace('\n','\r\n'); c=c.replace('\n','\r\n')
        assert s.count(a)==1,(f,s.count(a),a[:60]); s=s.replace(a,c)
    p.write_bytes(s.encode('utf8'))
sub('app.js',[("""  finally {
    // A broken optional module cannot prevent a valid peer comparison.
""","""  finally {
    // Before the scores: the last fill's book list and desk card, or a card past its age, must not enter this fill's total.
    try { window.syncTradePanels?.(d,document.body.classList.contains('stale')); } catch (e) { console.log(e); }
    // A broken optional module cannot prevent a valid peer comparison.
"""),("""      window.DashboardHealth?.report(d,null,'Score module unavailable');
    }
    window.syncTradePanels?.(d,document.body.classList.contains('stale'));
  }
""","""      window.DashboardHealth?.report(d,null,'Score module unavailable');
    }
  }
""")],True)
sub('insights.js',[("""      if (classic) {watch.hidden=true;paintKey='';proof();return;}
""","""      if (classic) {
        // The one call sits on the position card, which the original view keeps. It stays current there.
        watch.hidden=true;paintKey='';
        try { renderCall(); } catch { topCall(null); }
        proof();return;
      }
"""),("""    if (id==='marketEvidence' && classic) view(false);
""","""    if ((id==='marketEvidence'||id==='insCall') && classic) view(false);
"""),("""    if(!c){ callTop.hidden=true; set(callTop,''); return; }
""","""    if(!c){ callTop.hidden=true; callTop.title=''; set(callTop,''); return; }
""")],False)
