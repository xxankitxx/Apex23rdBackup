# scratch copy only: says which rule refused an observer reply
import io
p='static_dbg/session-panel.js'; s=io.open(p,encoding='utf8',newline='').read()
a="      if(p?.build!==header||!validSnapshot(s,p,elapsed))throw Error(problem);"
assert s.count(a)==1
s=s.replace(a,"""      { const g=s.gateway_time_s??s.published_s,ahead=+(p.at-g-elapsed/1000).toFixed(2);
        const r=p?.build!==header?'build':!session(s,p)?'session':p.at===s.published_s&&p.tx!==identity(s)?'same second, other trade facts':ahead>.25?'ahead of the page':!validSnapshot(s,p,elapsed)?'other':'';
        (window.__inv??=[]).push([+(performance.now()/1000).toFixed(1),r||'ok',ahead,Math.round(elapsed),+(p.at-s.published_s).toFixed(1)]); }
"""+a)
b="    }).catch(()=>{\n      fail=true;"
assert s.count(b)==1
s=s.replace(b,"    }).catch(()=>{\n      if(abort.signal.aborted)(window.__inv??=[]).push([+(performance.now()/1000).toFixed(1),'no answer in 2.4 s',0,Math.round(performance.now()-started),0]);\n      fail=true;")
io.open(p,'w',encoding='utf8',newline='').write(s)
