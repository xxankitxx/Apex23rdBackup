# scratch copy only: records why choose() returned no packet, and every reply of the observer
import io
p='static_dbg/session-panel.js'; s=io.open(p,encoding='utf8',newline='').read()
a="      if(fail || !same(s,p)||!mayUseObserver(s)||identity(s)!==p.tx"
assert s.count(a)==1
s=s.replace(a,"""      { const W=(window.__why??=[]),t=+(performance.now()/1000).toFixed(2);
        const r=!p?'nothing saved':fail?'fetch failed':!same(s,p)?'other day/session':!mayUseObserver(s)?'may not use':identity(s)!==p.tx?'identity':p.analysis?.paused?'paused':!p.analysis?.counts?'no counts':s.published_s-p.at>4.5?'older than 4.5':!Array.isArray(p.candidates)?'no candidates':'';
        W.push([t,r||'ok',p?+(s.published_s-p.at).toFixed(2):null,r==='identity'?[identity(s),p.tx]:0]); }
"""+a)
b="    }).catch(()=>{\n      fail=true;"
assert s.count(b)==1
s=s.replace(b,"    }).catch(er=>{\n      (window.__fail??=[]).push([+(performance.now()/1000).toFixed(2),problem||String(er).slice(0,80),Math.round(performance.now()-started)]);\n      fail=true;")
c="      saved=p;fail=false;"
assert s.count(c)==1
s=s.replace(c,"      (window.__got??=[]).push([+(performance.now()/1000).toFixed(2),p.at,Math.round(performance.now()-started)]);\n"+c)
io.open(p,'w',encoding='utf8',newline='').write(s)
