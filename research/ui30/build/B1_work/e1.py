R='D:/ApexOptions/research/ui30/build/B1_work/m/'
def sub(f,pairs):
    b=open(R+f,'rb').read().decode('utf8')
    for a,c in pairs:
        assert b.count(a)==1,(f,b.count(a),a[:90]); b=b.replace(a,c)
    open(R+f,'wb').write(b.encode('utf8'))
sub('insight-model.js',[
("""(() => {
  'use strict';
  const owners = [""","""(() => {
  'use strict';
  // SWITCHES. All five stand here, one line each: change true to false, or false to true, and reload the page and the
  // observer. As they stand they are how the page counted before 25 Dec; the owner decides (docs/194). Each day's saved
  // rows name the ones that differ. The recommended side is written after each.
  const SWITCH=Object.freeze({
    SOLD_BOOKS_COUNT: true,          // recommended false: a comparison book that has sold is not a vote
    CANCELLED_QUEUE_RULE: false,     // recommended true: a queue that shrank by cancelling is not buying or selling
    ANCHOR_BLOCKS_GRADE: true,       // recommended false: an unfinished AVWAP sequence no longer blocks the six-row grade
    LEVEL_HISTORY_REPAIR: false,     // recommended true: an ordinary late print no longer erases the tested levels
    REPEATED_OI_POLL_REPAIR: false,  // recommended true: the same open interest sent again is old news, not a new reading
  });
  window.ApexSwitches=SWITCH;
  const owners = ["""),
("const grade=!available ? 'Insufficient evidence' : pending || contested","const grade=!available ? 'Insufficient evidence' : pending && SWITCH.ANCHOR_BLOCKS_GRADE || contested"),
("""    version:4,      // 4 (docs/194): every reading has an age limit; books = those holding now; the lean is read as numbers
""","""    version:4,      // 4 (25 Dec, docs/194): the forecast is for this exact strike and expiry, every reading has an age
                    //   limit, the forecaster's lean is read as numbers. A turned SWITCH is written beside the version.
"""),
("""    min:3,          // fewer readings than this: NOT ENOUGH READINGS
    hold_s:5,       // a valid reading stays on screen this long when the next is momentarily invalid
""","""    min:3,          // fewer readings than this: TOO FEW ANSWERS
    hold_s:35,      // a valid total stays on screen this long, with its age, when the next is momentarily invalid
"""),
("""    word_s:10,      // or when""","""    word_gap_s:5,   // (after a silence longer than this the word starts afresh)
    word_s:10,      // or when"""),
("at-prev.at>CALL.hold_s || prev.bucket===c.bucket","at-prev.at>CALL.word_gap_s || prev.bucket===c.bucket"),
("""evidence:'Six-row evidence',winchance:'Ends-in-profit chance',reach:'Target before stop',
    forecast:'Premium forecast',conditions:'Market conditions',sidenow:'Which side now',books:'Books on this side',
    sidewatch:'Side watch',premium:'Premium held up',desks:'Trade card desks',lab:'Forecaster lean'});""",
"""evidence:'Market evidence',winchance:'Ends-in-profit chance',reach:'Target before stop',
    forecast:'Option forecast',conditions:'Market push',sidenow:'Day direction',books:'Other books',
    sidewatch:'Option chart',premium:'Option holding up',desks:'Past patterns',lab:'Next 2 minutes'});"""),
("""      if(!young(s,s.forecast?.t,CALL.old.forecast)) return null;
      const rows=Array.isArray(s.forecast?.rows) ? s.forecast.rows.filter(r=>r && r.side===a.side) : [];
      // The engine labels a held contract "exe" while it would still buy it (pred.py, "exe" wins), so holding accepts both.
      const at=tag=>rows.find(r=>r.strike===a.strike && r.tag===tag);
      const r=s.pos ? at('held') || at('exe') : at('exe') || rows.find(r=>r.tag==='exe');
""","""      const f=s.forecast;
      // One contract's forecast says nothing about another strike or expiry. No exact row: no reading.
      if(!f || f.expiry!=null && f.expiry!==s.w0 || !young(s,f.t,CALL.old.forecast)) return null;
      const at=(list,tags)=>Array.isArray(list) ? list.find(r=>r && r.side===a.side && r.strike===a.strike && tags.includes(r.tag)) : null;
      // "exe" the engine would buy it, "held" a book holds it, `near` the at-the-money contracts it also scores.
      const r=at(f.rows,['exe','held']) || at(f.near,['near']);
"""),
("""      // One population only: every other book, and only those HOLDING a side now. A book that has sold is not a vote.
      // The account's own other book is on its own line of the panel; it never stands in for this list (docs/194).
      const v=x?.agree;
      if(!v ||""","""      const v=x?.agree;
      if(SWITCH.SOLD_BOOKS_COUNT){
        if(v && Array.isArray(v.agree) && Array.isArray(v.disagree) && v.agree.length+v.disagree.length>0)
          return (v.agree.length-v.disagree.length)/(v.agree.length+v.disagree.length);
        const rows=a?.context?.peers?.rows;
        if(!Array.isArray(rows)) return null;
        const f=rows.filter(r=>r.state==='for').length, g=rows.filter(r=>r.state==='against').length;
        return f+g ? (f-g)/(f+g) : null;
      }
      // One population only: every other book, and only those HOLDING a side now. A book that has sold is not a vote.
      // The account's own other book is on its own line of the panel; it never stands in for this list (docs/194).
      if(!v ||"""),
("v.day!==s.now.slice(0,10) ||\n         !young(s,v.made,CALL.old.sidewatch)","v.day!==s.now.slice(0,10) ||\n         v.expiry!=null && v.expiry!==s.w0 || !young(s,v.made,CALL.old.sidewatch)"),
("v.day && v.day!==s.now.slice(0,10) ||\n         !youngMinute","v.day && v.day!==s.now.slice(0,10) ||\n         v.expiry!=null && v.expiry!==s.w0 || !youngMinute"),
("""    if(c.policy==='summit' && Array.isArray(c.members)) {
      const names=c.members.map(m=>m?.book);
      if(names.length===Object.keys(BOOKS).length && new Set(names).size===names.length && names.every(known)) members=names;
    }
    const declared=Array.isArray(a.expected);
    if((c.policy==='summit' && c.members!=null""","""    const size=c.policy==='summit'?Object.keys(BOOKS).length:c.policy==='pair'?2:0;
    if(size && Array.isArray(c.members)) {
      const names=c.members.map(m=>m?.book);
      if(names.length===size && new Set(names).size===size && names.every(known) && names.includes(p.src)) members=names;
    }
    const declared=Array.isArray(a.expected);
    // The account's own member list decides. A declared list that disagrees with it is never shown.
    if((size && c.members!=null"""),
("badge:'NOT ENOUGH READINGS'","badge:'TOO FEW ANSWERS'"),
("""{take:'HOLD',cheaper:'HOLD · WEAK',away:'STAY AWAY · exit rules decide'}[bucket] :
      {take:'TAKE',cheaper:'TAKE CHEAPER',away:'STAY AWAY'}[bucket];""","""{take:'HOLD',cheaper:'SPLIT',away:'AGAINST'}[bucket] :
      {take:'TAKE',cheaper:'NO CLEAR LEAD',away:'STAY AWAY'}[bucket];"""),
("  // One badge, three states. STAY AWAY while holding sells nothing","""  // The printed total and each reading's part of it, in whole points that add up to it exactly.
  // A total that has not reached a line never prints as the line: +19.6 is +19. The model's total is untouched.
  function callShares(c) {
    const on=(c?.rows||[]).filter(r=>r.weight>0 && r.x!=null), all=on.reduce((n,r)=>n+r.weight,0);
    if(!all || !num(c.total)) return {total:null,by:{}};
    let want=Math.round(c.total);
    if(c.total<CALL.take && want>=CALL.take) want=CALL.take-1;
    if(c.total>CALL.away && want<=CALL.away) want=CALL.away+1;
    // Round every part down, then give the points left over to the largest remainders.
    const p=on.map((r,i)=>{ const e=100*r.weight*r.x/all, f=Math.floor(e+1e-9), d=e-f; return {id:r.id,i,f,rest:d>1e-9?d:0}; });
    let left=want-p.reduce((n,q)=>n+q.f,0);
    for(const q of [...p].sort((a,b)=>b.rest-a.rest||a.f-b.f||a.i-b.i)) if(left>0){ q.f++; left--; }
    for(const q of [...p].sort((a,b)=>b.f-a.f||a.i-b.i)) if(left<0 && q.f>0){ q.f--; left++; }
    return {total:want+0,by:Object.fromEntries(p.map(q=>[q.id,q.f+0]))};
  }
  // One badge, three states. AGAINST while holding sells nothing"""),
("return {v:CALL.version,b:c.bucket,","return {v:CALL.version,...(turned().length?{sw:turned()}:{}),b:c.bucket,"),
("  // The key a held value belongs to:","""  // The switches standing on the recommended side, by name. Empty = the counting of before 25 Dec.
  const STANDS={SOLD_BOOKS_COUNT:true,CANCELLED_QUEUE_RULE:false,ANCHOR_BLOCKS_GRADE:true,LEVEL_HISTORY_REPAIR:false,REPEATED_OI_POLL_REPAIR:false};
  const turned=()=>Object.keys(SWITCH).filter(k=>SWITCH[k]!==STANDS[k]);
  // The six-row grade in words. "Mixed" read as a second verdict beside the one total (docs/194).
  const gradeWord=g=>g==='Mixed'?'No clear side':g;
  // The key a held value belongs to:"""),
("text:a.grade+' · '+sig(a.score)}","text:gradeWord(a.grade)+' · '+sig(a.score)}"),
("'Grade · '+a.grade+'.'","'Grade · '+gradeWord(a.grade)+'.'"),
("window.ApexEvidence={CALL,callTotal,callState,callRecord,steady,steadyWord,","window.ApexEvidence={CALL,SWITCH,turned,gradeWord,callTotal,callShares,callDepth,callMoved,callState,callRecord,steady,steadyWord,saleLine,SALE,"),
])
