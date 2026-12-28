# Applies the level picture to fresh copies of the page's files and writes the line patch. py -3.13 make_patch.py
import os,shutil,difflib
S='D:/ApexOptions/apex/static/';H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'
os.makedirs(H+'orig',exist_ok=True)
def read(p): return open(p,encoding='utf8',newline='').read()
def edit(s,pairs,f):
    for a,b in pairs:
        if '\r\n' in s: a,b=a.replace('\n','\r\n'),b.replace('\n','\r\n')
        assert s.count(a)==1,(f,s.count(a),a[:120]); s=s.replace(a,b)
    return s
E={
'insight-levels.js':[("    const ruler=d?{price:d.px,above:post(d.up),below:post(d.down)}:null;",
 "    // `near`: the levels around the price with every settled test (time, side, how it ended), for the level picture (level-scene.js).\n"
 "    const near16=()=>d.ladder.slice(0,16).map(({z})=>({id:z.id,at:z.p,w:z.w,tests:[...z.reactions.map(x=>[x.t,x.side,'held']),...z.fails.map(x=>[x.t,x.side,x.kind])]}));\n"
 "    const ruler=d?{price:d.px,above:post(d.up),below:post(d.down),now,near:near16()}:null;")],
'app.js':[('Object.assign(v, { status: "held", src: p.src || s.conductor?.src || null,','Object.assign(v, { status: "held", delta: p.g?.delta ?? null, gamma: p.g?.gamma ?? null, src: p.src || s.conductor?.src || null,')],
'live-card.js':[("      m.small.forEach((q, i) => { const [e, a, b, s] = smalls[i]; put(a, q.label);","      m.small.forEach((q, i) => { const [e, a, b, s] = smalls[i];\n        if (i === 1 && root.ApexLevelPicture) return root.ApexLevelPicture.small(e);      // the level picture (level-live.js); without that file the line of words as before\n        put(a, q.label);")],
'index.html':[
 ('<link rel="stylesheet" href="/static/live-card.css">','<link rel="stylesheet" href="/static/live-card.css">\n<link rel="stylesheet" href="/static/level-scene.css">'),
 ('<script src="/static/live-card.js" defer></script>','<script src="/static/chance_reached.js" defer></script>\n<script src="/static/level-scene.js" defer></script>\n<script src="/static/level-live.js" defer></script>\n<script src="/static/live-card.js" defer></script>'),
 ('        <div id="insContent">\n','        <div id="insContent">\n          <div id="levelScene"></div>\n')],
}
out=[]
for f in ['insight-levels.js','app.js','live-card.js','insights.js','index.html']:
    shutil.copy2(S+f,H+'orig/'+f); s=read(H+'orig/'+f)
    if f=='insights.js':      # the old ruler of 230 x 84 on the third card of the fold goes: the picture stands above it
        i=s.index("    if(r.id==='structure' && f?.ruler){"); j=s.index("    if(r.id==='position' && f?.oi){"); assert 0<s[i:j].count('\n')<=6; t=s[:i]+s[j:]
    else: t=edit(s,E[f],f)
    open(H+'static/'+f,'w',encoding='utf8',newline='').write(t)
    st=os.stat(S+f); import time
    print(f,st.st_size,time.strftime('%H:%M:%S',time.localtime(st.st_mtime)),'CRLF' if '\r\n' in s else 'LF')
    out+=difflib.unified_diff(s.replace('\r\n','\n').splitlines(True),t.replace('\r\n','\n').splitlines(True),'a/apex/static/'+f,'b/apex/static/'+f,n=2)
open(H+'22_level_picture.patch','w',encoding='utf8',newline='\n').write(''.join(x if x.endswith('\n') else x+'\n' for x in out))
s=read(H+'static/index.html'); a='<script src="/static/level-live.js" defer></script>'; assert s.count(a)==1
open(H+'static/index.html','w',encoding='utf8',newline='').write(s.replace(a,"<script>window.ApexUsualMinute=6.45;/* only in this test copy: Nifty's usual minute of the 20 sessions before 24 December */</script>"+a))
for f in ['level-scene.js','level-scene.css','level-live.js']: shutil.copy2(H+f,H+'static/'+f)
print('patch lines',sum(x[0] in '+-' and x[:3] not in ('+++','---') for x in out))
