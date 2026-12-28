# Applies the two display changes to COPIES in fix_card/ and fix_word/ and writes line patches. The project's own files are only read.
#  08_card.patch: the folded level row prints the next level and its record instead of a sign and hundredths of a point. The words travel in the row's own
#                 `face` field, which every reading carries (the drill-down `facts` are missing from readings of other strikes).
#                 The ruler under it no longer calls a level "untested" that was tested and did not hold.
#  08_word.patch: "strength" becomes "score weight" where it stands beside a level (labels only; saved field names stay).
import os,shutil,subprocess,time
here=os.path.dirname(os.path.abspath(__file__)); src='D:/ApexOptions/apex/static'; tst='D:/ApexOptions/tests'
def put(folder,name,root,pairs):
    os.makedirs(f'{here}/{folder}',exist_ok=True); p=f'{here}/{folder}/{name}'; shutil.copy2(f'{root}/{name}',p); st=os.stat(p)
    print(folder,name,st.st_size,'bytes',time.strftime('%H:%M:%S',time.localtime(st.st_mtime)))
    s=open(p,encoding='utf8',newline='').read()
    for a,b in pairs:
        assert s.count(a)==1,(name,s.count(a),a[:80]); s=s.replace(a,b)
    open(p,'w',encoding='utf8',newline='').write(s)
CARD={
 'insight-levels.js':[
  ("  function structure(s,side,now,source,more) {\n",
   "  // The closed row's words: the next level on this side and what happened there. A map and a record: no sign, no points,\n"
   "  // no odds (docs/195 part 8: levels that had held held again no more often than new ones). The distance is on the ruler.\n"
   "  // An age is printed only from 15 seconds without a trade, in steps of ten: shorter pauses are ordinary (docs/195 part 8).\n"
   "  const mapWords=(v,up,now,age)=>{\n"
   "    const n=v?v.count+v.failed+v.stalled:0, ago=n?now-v.lastTest.t:0, long=x=>x<60?10*Math.floor(x/10)+' s':Math.floor(x/60)+' min';\n"
   "    const when=age>=15?'price '+long(age)+' old':n?'tested '+(ago<60?'just now':long(ago)+' ago'):'';\n"
   "    return (up?'▲ ':'▼ ')+(!v?'none · no level in view':whole(v.z.p)+' · futures · '+(n?'held '+v.count+' of '+n:'not tested yet'))+(when?' · '+when:'');\n"
   "  };\n"
   "  function structure(s,side,now,source,more) {\n"),
  ("tone:b.tone})),tables,record,ruler};\n    if(!quality){\n",
   "tone:b.tone})),tables,record,ruler};\n"
   "    // While the futures price is not fresh, today's last map stands with its age. Yesterday's never does.\n"
   "    const kept=desks.get('FUT'), map=d||(kept?.hard===[s.now.slice(0,10),s.w0,s.mode].join('/')?kept:null);\n"
   "    const face=map?mapWords(direction>0?map.up:map.down,direction>0,now,now-map.t):'';\n"
   "    if(!quality){\n"),
  ("        scope,reactions,facts,reliability:0,covered:0,depth};\n","        scope,face,reactions,facts,reliability:0,covered:0,depth};\n"),
  ("quality:covered,reliability,covered,depth,scope,\n","quality:covered,reliability,covered,depth,scope,face,\n")],
 'insights.js':[
  ("${v.tested?'':' · untested'}","${v.tested?'':v.failed?' · failed':' · untested'}"),
  ("'. Solid dot: tested. Hollow dot: not tested yet.'","'. Futures prices. Solid dot: it has held. Hollow dot: it has not.'"),
  ("      const r=a.rows[i], b=c.querySelector('b');\n      text(b,sig(r.value)); b.className='ins-'+tone(r.value);\n",
   "      const r=a.rows[i], b=c.querySelector('b'), own=r.id==='structure'&&r.face?r.face.split(' · '):null;   // the level row is a map: its own words, no colour\n"
   "      text(b,own?own[0]:sig(r.value)); b.className='ins-'+(own?'quiet':tone(r.value));\n"),
  ("      text(c.querySelector('small'),state6+scope+(","      text(c.querySelector('small'),own?own.slice(1).join(' · '):state6+scope+(")],
 'dashboard-health.js':[("label:r.label,value:sig(r.value),","label:r.label,value:r.id==='structure'&&r.face?r.face.split(' · ')[0]:sig(r.value),")]}
WORD={
 'insight-levels.js':[("' · strength '+z.strength+'/100","' · score weight '+z.strength+'/100"),("'Approach pts/s','Strength',","'Approach pts/s','Score weight',"),
  ("'Support','Held / failed','Strength','Resistance','Held / failed','Strength']","'Support','Held / failed','Score weight','Resistance','Held / failed','Score weight']")],
 'session-panel.js':[("table('Levels · strength · confirmed reactions'","table('Levels · score weight · confirmed reactions'")]}
for f,p in CARD.items(): put('fix_card',f,src,p)
for f,p in WORD.items(): put('fix_word',f,src,p)
put('fix_word','ideas182_levels.cjs',tst,[("'Approach pts/s','Strength',","'Approach pts/s','Score weight',")])
def patch(folder,out,items):
    text=''
    for root,names in items:
        for n in names:
            r=subprocess.run(['git','diff','--no-index','--no-color','-U1',f'{root}/{n}',f'{here}/{folder}/{n}'],capture_output=True,cwd=here).stdout.decode('utf8')
            rel=('apex/static/' if root==src else 'tests/')+n; L=r.split('\n'); i=[k for k,l in enumerate(L) if l.startswith('@@')][0]
            text+=f'--- a/{rel}\n+++ b/{rel}\n'+'\n'.join(L[i:])
    open(f'{here}/{out}','w',encoding='utf8',newline='').write(text); print(out,len(text),'bytes')
patch('fix_card','08_card.patch',[(src,list(CARD))]); patch('fix_word','08_word.patch',[(src,list(WORD)),(tst,['ideas182_levels.cjs'])])
