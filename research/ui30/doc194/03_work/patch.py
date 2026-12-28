"""Applies the fix to a tree. Usage: patch.py ROOT. Exact strings, each must occur once; line endings are kept."""
import sys
R=sys.argv[1]+'/'
def sub(f,pairs):
    b=open(R+f,'rb').read().decode('utf8'); nl='\r\n' if '\r\n' in b else '\n'
    for a,c in pairs:
        a,c=a.replace('\n',nl),c.replace('\n',nl)
        assert b.count(a)==1,(f,b.count(a),a[:60]); b=b.replace(a,c)
    open(R+f,'wb').write(b.encode('utf8'))
sub('apex/static/insight-model.js',[
("""    version:3,      // 3 (24 Dec): the forecast is read while holding under either engine label
""","""    version:4,      // 4 (25 Dec): the forecast must be for this exact strike and expiry, never a neighbour's
"""),
("""      const rows=Array.isArray(s.forecast?.rows) ? s.forecast.rows.filter(r=>r && r.side===a.side) : [];
      // The engine labels a held contract "exe" while it would still buy it (pred.py, "exe" wins), so holding accepts both.
      const at=tag=>rows.find(r=>r.strike===a.strike && r.tag===tag);
      const r=s.pos ? at('held') || at('exe') : at('exe') || rows.find(r=>r.tag==='exe');
""","""      const f=s.forecast;
      // One contract's forecast says nothing about another strike or expiry. No exact row: no reading.
      if(!f || f.expiry!=null && f.expiry!==s.w0 ||
         s.mode==='live' && num(f.t) && num(s.published_s) && Math.abs(s.published_s-f.t)>5) return null;
      const at=(list,tags)=>Array.isArray(list) ? list.find(r=>r && r.side===a.side && r.strike===a.strike && tags.includes(r.tag)) : null;
      // "exe" the engine would buy it, "held" a book holds it, `near` the at-the-money contracts it also scores.
      const r=at(f.rows,['exe','held']) || at(f.near,['near']);
"""),
("""      if(!v || v.ok!==true || typeof s.now!=='string' || v.day!==s.now.slice(0,10) ||
""","""      if(!v || v.ok!==true || typeof s.now!=='string' || v.day!==s.now.slice(0,10) || v.expiry!=null && v.expiry!==s.w0 ||
"""),
("""v.day && v.day!==s.now.slice(0,10)) return null;
""","""v.day && v.day!==s.now.slice(0,10) ||
         v.expiry!=null && v.expiry!==s.w0) return null;
      // The file is written once a minute. The observer's own limit: three minutes.
      const min=t=>60*t.slice(0,2)+Number(t.slice(3,5));
      if(s.mode==='live' && typeof v.t==='string' && !(Math.abs(min(s.now.slice(11,16))-min(v.t))<=3)) return null;
"""),
("""    let members=null;
    if(c.policy==='summit' && Array.isArray(c.members)) {
      const names=c.members.map(m=>m?.book);
      if(names.length===Object.keys(BOOKS).length && new Set(names).size===names.length && names.every(known)) members=names;
    }
    const declared=Array.isArray(a.expected);
    if((c.policy==='summit' && c.members!=null && !members) || (!declared && !members)) return none;
""","""    let members=null;
    const size=c.policy==='summit'?Object.keys(BOOKS).length:c.policy==='pair'?2:0;
    if(size && Array.isArray(c.members)) {
      const names=c.members.map(m=>m?.book);
      if(names.length===size && new Set(names).size===size && names.every(known) && names.includes(p.src)) members=names;
    }
    const declared=Array.isArray(a.expected);
    // The account's own member list decides. A declared list that disagrees with it is never shown.
    if((size && c.members!=null && !members) || (!declared && !members)) return none;
"""),
])
sub('apex/static/app.js',[
("""  if(cd.policy==="pair") return "Pair · Pullback first, Opening range second";
""","""  if(cd.policy==="pair") {
    const m = Array.isArray(cd.members) ? cd.members.map(x=>x?.book) : [];
    return m.join()==="apex_edge,spot_orb45" ? "Pair · Pullback first, Opening range second" :
      "Pair · " + (m.map(b=>REF_BOOK[b]||String(b)).join(", then ") || "member list missing");
  }
"""),
])
sub('tests/live187_panel.cjs',[("assert.equal(E.CALL.version,3);","assert.equal(E.CALL.version,4);")])
sub('apex/engine/pred.py',[
("""        rows = []
        for key, c in self.cur.items():
            tag = self.tags.get(key)
            if tag is None and self.exe is not None:
                continue
            f = c["f"]
""","""        rows, near = [], []
        for key, c in self.cur.items():
            tag = self.tags.get(key)
            f = c["f"]
            if tag is None and self.exe is not None:     # scored already: the LIVE call reads the strike it shows, no other
                near.append(dict(strike=float(key[0]), side="CE" if key[1] == 0 else "PE", tag="near",
                                 up=round(float(f["pT"][hm]), 4), down=round(float(f["pA"][hm]), 4)))
                continue
"""),
("expiry=self.expiry, rows=rows, missing=missing,","expiry=self.expiry, rows=rows, near=near, missing=missing,"),
])
