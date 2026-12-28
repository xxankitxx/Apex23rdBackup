"""Applies agent 04's display patch to the copy. Each old text must be there exactly once."""
import io,sys
R='D:/ApexOptions/research/ui30/doc194/04_work/copy/'
def sub(f,pairs):
    s=io.open(R+f,encoding='utf8',newline='').read()
    for a,b in pairs:
        assert s.count(a)==1,(f,s.count(a),a[:70]); s=s.replace(a,b)
    io.open(R+f,'w',encoding='utf8',newline='').write(s)
sub('apex/static/insight-model.js',[
("    version:3,      // 3 (24 Dec): the forecast is read while holding under either engine label\n",
 "    version:4,      // 4 (docs/194): every reading has an age limit; books = those holding now; the lean is read as numbers\n"
 "                    // 3 (24 Dec): the forecast is read while holding under either engine label\n"),
("    age_s:2,        // a held reading older than this shows its age\n",
 "    age_s:2,        // a held reading older than this shows its age\n"
 "    // How old a reading may be and still count, in seconds: about two of its writer's periods, so one missed write\n"
 "    // never blinks it and a stopped writer never counts. premium and desks are stamped by the minute.\n"
 "    old:Object.freeze({forecast:5,voice:5,sidewatch:150,premium:180,card:12,desks:180,lab:10}),\n"),
("    sidewatch:'Side watch',",
 "    sidewatch:'Side watch',"),
("  const num=x=>typeof x==='number' && valid(x);\n",
 "  const num=x=>typeof x==='number' && valid(x);\n"
 "  // Live only: a source with a time must be young enough and not from the future. Without a time the caller's own test stands.\n"
 "  const young=(s,at,limit)=>s.mode!=='live' || !num(at) || !num(s.published_s) || s.published_s-at<=limit && at-s.published_s<=5;\n"
 "  // The same for a source stamped only 'HH:MM' (the minute it describes).\n"
 "  const youngMinute=(s,t,limit)=>{\n"
 "    const a=/^(\\d\\d):(\\d\\d)/.exec(typeof t==='string'?t:''), b=/^(\\d\\d):(\\d\\d)/.exec(typeof s.now==='string'?s.now.slice(11):'');\n"
 "    return s.mode!=='live' || !a || !b || Math.abs((b[1]-a[1])*3600+(b[2]-a[2])*60)<=limit;\n"
 "  };\n"),
("    forecast:(s,a)=>{\n",
 "    forecast:(s,a)=>{\n      if(!young(s,s.forecast?.t,CALL.old.forecast)) return null;\n"),
("      const list=s.voice?.hold?.cond?.readings;\n      if(!Array.isArray(list) || !list.length) return null;\n",
 "      const list=s.voice?.hold?.cond?.readings;\n      if(!Array.isArray(list) || !list.length || !young(s,s.voice.t,CALL.old.voice)) return null;\n"),
("      if(!n || typeof n!=='object') return null;\n      if(n.side",
 "      if(!n || typeof n!=='object' || !young(s,s.voice.t,CALL.old.voice)) return null;\n      if(n.side"),
("""      const v=x?.agree;
      if(v && Array.isArray(v.agree) && Array.isArray(v.disagree) && v.agree.length+v.disagree.length>0)
        return (v.agree.length-v.disagree.length)/(v.agree.length+v.disagree.length);
      const rows=a?.context?.peers?.rows;
      if(!Array.isArray(rows)) return null;
      const f=rows.filter(r=>r.state==='for').length, g=rows.filter(r=>r.state==='against').length;
      return f+g ? (f-g)/(f+g) : null;
""","""      // One population only: every other book, and only those HOLDING a side now. A book that has sold is not a vote.
      // The account's own other book is on its own line of the panel; it never stands in for this list (docs/194).
      const v=x?.agree;
      if(!v || !Array.isArray(v.agree) || !Array.isArray(v.disagree)) return null;
      const f=v.agree.filter(r=>r?.held===true).length, g=v.disagree.filter(r=>r?.held===true).length;
      return f+g ? (f-g)/(f+g) : null;
"""),
("         num(v.made) && num(s.published_s) && s.mode==='live' && Math.abs(s.published_s-v.made)>200) return null;\n",
 "         !young(s,v.made,CALL.old.sidewatch)) return null;\n"),
("v.day && v.day!==s.now.slice(0,10)) return null;\n      const live=",
 "v.day && v.day!==s.now.slice(0,10) ||\n         !youngMinute(s,v.t,CALL.old.premium)) return null;\n      const live="),
("      if(!v || v.ready!==true || !Array.isArray(v.desks)) return null;\n",
 "      if(!v || v.ready!==true || !Array.isArray(v.desks) ||\n         !young(s,v.made,CALL.old.card) || !youngMinute(s,v.t,CALL.old.desks)) return null;\n"),
("""      const way=(x?.lab?.plain?.rows||[]).find(r=>r?.k==='way');
      const m=way && /(no lean|(slight|clear) lean (up|down))/i.exec(String(way.text));
      if(!m) return null;
      if(!m[2]) return 0;
      const size=m[2].toLowerCase()==='clear'?1:CALL.full.lean, up=m[3].toLowerCase()==='up';
      return (up===(a.side==='CE')?1:-1)*size;
""","""      // The forecaster's own numbers for the next 2 minutes (1 when 2 is past the close), cut where its sentence is cut
      // (forecast_lab/core.py: LEAN_SD .15, clear from .35). Never its words.
      const p=x?.lab;
      if(!p || p.ok===false || p.stale || p.warm || !Array.isArray(p.path) || !young(s,p.t,CALL.old.lab)) return null;
      const w=p.path.find(r=>r?.h===120) || p.path.find(r=>r?.h===60);
      if(!w || !num(w.mu) || !num(w.sd) || w.sd<=0) return null;
      const z=w.mu/w.sd, size=Math.abs(z);
      return size<.15 ? 0 : (z>0===(a.side==='CE')?1:-1)*(size>=.35?1:CALL.full.lean);
"""),
])
sub('apex/static/insights.js',[
("      `<small>total of ${c.n} of ${c.of} readings",
 "      (a.depthShort?'<span class=\"need\" title=\"The visible bids do not take the whole quantity.\">thin bids</span>':a.essential===false?'<span class=\"need\" title=\"Bids for the whole quantity are not confirmed now.\">sale size not checked</span>':'')+\n"
 "      `<small>total of ${c.n} of ${c.of} readings"),
])
# ENGINE, display module: the file is written again when a listed book sells, not only when its name joins or leaves
sub('apex/engine/agree.py',[
('sig = ("open", key, tuple(x["book"] for x in ag), tuple(x["book"] for x in dis), pt["p"])',
 'sig = ("open", key, tuple((x["book"], x["held"]) for x in ag), tuple((x["book"], x["held"]) for x in dis), pt["p"])')])
