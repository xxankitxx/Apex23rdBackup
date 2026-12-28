"""Makes patched copies of insight-model.js, insights.js (and the two test files they touch) under tree/. Installs nothing."""
import os, shutil
R='D:/ApexOptions/'; T=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/tree/'
shutil.rmtree(T,ignore_errors=True)
shutil.copytree(R+'apex/static',T+'apex/static')
shutil.copy(R+'apex/session_evidence.cjs',T+'apex/session_evidence.cjs')
os.makedirs(T+'tests')
for f in os.listdir(R+'tests'):
    if f.endswith('.cjs'): shutil.copy(R+'tests/'+f,T+'tests/'+f)
for d in('fixtures','js'):
    if os.path.isdir(R+'tests/'+d): shutil.copytree(R+'tests/'+d,T+'tests/'+d)
def edit(f,pairs):
    s=open(R+f,encoding='utf8',newline='').read()
    for a,b in pairs:
        assert s.count(a)==1,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(T+f,'w',encoding='utf8',newline='').write(s)

edit('apex/static/insight-model.js',[
("    age_s:2,        // a held reading older than this shows its age\n",
 "    age_s:0,        // a held reading older than this shows its age: any held reading does\n"
 "    word_by:5,      // the WORD changes at once when the total is this far past a line,\n"
 "    word_s:10,      // or when it has stayed past the line this long. The number is never held back.\n"),
("""    const bucket=total>=CALL.take?'take':total<=CALL.away?'away':'cheaper';
    const badge=holding ? {take:'HOLD',cheaper:'HOLD · WEAK',away:'STAY AWAY · exit rules decide'}[bucket] :
      {take:'TAKE',cheaper:'TAKE CHEAPER',away:'STAY AWAY'}[bucket];
    return {bucket,badge,tone:{take:'plus',cheaper:'need',away:'minus'}[bucket]};
  }
""","""    return callWord(total>=CALL.take?'take':total<=CALL.away?'away':'cheaper',holding);
  }
  function callWord(bucket,holding) {
    const badge=holding ? {take:'HOLD',cheaper:'HOLD · WEAK',away:'STAY AWAY · exit rules decide'}[bucket] :
      {take:'TAKE',cheaper:'TAKE CHEAPER',away:'STAY AWAY'}[bucket];
    return {bucket,badge,tone:{take:'plus',cheaper:'need',away:'minus'}[bucket]};
  }
  // Steadies the WORD only. The total, the count and the rows of `c` pass through untouched.
  // `prev` is the last {key,at,bucket,since}: `since` is when the total first stood past the line.
  // The word follows at once when the total is word_by past the line, else after word_s seconds.
  // `crossing` is the line being crossed while the word waits. Trade records keep the raw state (callMark).
  function steadyWord(prev,key,at,c) {
    if(!c || c.bucket==='none' || !num(c.total) || !num(at)) return {keep:prev||null,call:c||null};
    const raw=()=>({keep:{key,at,bucket:c.bucket,since:null},call:c});
    if(!prev || prev.key!==key || at<prev.at || at-prev.at>CALL.hold_s || prev.bucket===c.bucket) return raw();
    const order=['away','cheaper','take'], up=order.indexOf(c.bucket)>order.indexOf(prev.bucket);
    const line=up ? (prev.bucket==='away'?CALL.away:CALL.take) : (prev.bucket==='take'?CALL.take:CALL.away);
    const since=prev.since??at;
    if(Math.abs(c.total-line)>=CALL.word_by || at-since>=CALL.word_s) return raw();
    return {keep:{key,at,bucket:prev.bucket,since},call:{...c,...callWord(prev.bucket,c.holding),crossing:line}};
  }
"""),
("""  // counts under `versions`. A record without a version is version 1.
""","""  // counts under `versions`. A record without a version is version 1.
  // Only a call read within FILL_LAG seconds of the purchase is counted. A first reading later
  // than that is listed under `late`, a trade with no call at all under `missing`.
"""),
("versions={[CALL.version]:out}, rows=[];\n","versions={[CALL.version]:out}, rows=[], late=[], missing=[];\n"),
("""c=(st?.fill||st?.first)?.call;
      if(!t || r.held || !c || !Object.hasOwn(out,c.b)) continue;
""","""c=st?.fill?.call, f=c?null:st?.first?.call;
      if(!t || r.held) continue;
"""),
("""      const v=c.v===undefined?1:c.v;
      if(!Number""","""      const id=t.key+'@'+t.t_in, won=money>0;
      if(!c){
        if(f && f.v===CALL.version && Object.hasOwn(out,f.b)) late.push({id,b:f.b,won,money,lag:st.first.lag??null});
        else missing.push({id,won,money});
        continue;
      }
      if(!Object.hasOwn(out,c.b)) continue;
      const v=c.v===undefined?1:c.v;
      if(!Number"""),
("rows.push({id:t.key+'@'+t.t_in,b:c.b,won:money>0,total:c.total??null});","rows.push({id,b:c.b,won,total:c.total??null,money});"),
("    return {counts:out,rows,versions};","    return {counts:out,rows,versions,late,missing};"),
("callRecord,steady,steadyKey,","callRecord,steady,steadyWord,steadyKey,"),
])
edit('apex/static/insights.js',[
# age of any kept reading, and the kept score's own coverage
("` <i class=\"ins-aged\">${Math.round(age)}s ago</i>`","` <i class=\"ins-aged\">${Math.max(1,Math.round(age))}s ago</i>`"),
("a.score!=null?{score:a.score,grade:a.grade}:null","a.score!=null?{score:a.score,grade:a.grade,coverage:a.coverage}:null"),
("${labels(a,live.score)} · ${covered(a.coverage)} covered","${labels(a,live.score)} · ${covered(live.score?.held?live.score.value.coverage:a.coverage)} covered"),
("const price=!s.pos && c.bucket==='cheaper'?","const price=!s.pos && !live.call.held && c.bucket==='cheaper'?"),
# rounding edge
("  // The call's own record. One versioned key;","""  // The total as printed. A total that has not reached a line never prints as the line: +19.6, not +20.
  const shownTotal=n=>{
    const line=Number.isFinite(n) && [callCfg.take,callCfg.away].find(v=>Math.round(n)===v && Math.abs(n)<Math.abs(v));
    return line ? (n>0?'+':'−')+(Math.floor(Math.abs(n)*10+1e-9)/10).toFixed(1) : whole(n);
  };
  const crossing=c=>c.crossing?' · at the '+whole(c.crossing)+' line':'';
  // The call's own record. One versioned key;"""),
("`Total ${whole(c.total)} from","`Total ${shownTotal(c.total)} from"),
("${c.bucket==='none'?'—':whole(c.total)}</b>`+\n","${c.bucket==='none'?'—':shownTotal(c.total)}</b>`+\n"),
("${c.bucket==='none'?'—':whole(c.total)}</b><small>total · −100 to +100</small>","${c.bucket==='none'?'—':shownTotal(c.total)}</b><small>total · −100 to +100${crossing(c)}</small>"),
("${o.bucket==='none'?'':' · '+whole(o.total)}","${o.bucket==='none'?'':' · '+shownTotal(o.total)}"),
("${s.pos?'held':'not bought'}${live.call?.held?","${s.pos?'held':'not bought'}${crossing(c)}${live.call?.held?"),
# the steady word
("let keepScore=null, keepCall=null, keepOther=null, live=","let keepScore=null, keepCall=null, keepOther=null, wordCall=null, wordOther=null, live="),
("keepScore=keepCall=keepOther=null; live=","keepScore=keepCall=keepOther=wordCall=wordOther=null; live="),
("    live.call=model.steady(keepCall,key,at,c && c.bucket!=='none'?c:null);\n",
 "    const w=model.steadyWord(wordCall,key,at,c);\n    wordCall=w.keep;\n    live.call=model.steady(keepCall,key,at,c && c.bucket!=='none'?w.call:null);\n"),
("      live.other=model.steady(keepOther,model.steadyKey(state,frame.other),at,o && o.bucket!=='none'?o:null);\n",
 "      const otherKey=model.steadyKey(state,frame.other), ow=model.steadyWord(wordOther,otherKey,at,o);\n      wordOther=ow.keep;\n      live.other=model.steady(keepOther,otherKey,at,o && o.bucket!=='none'?ow.call:null);\n"),
("    } else keepOther=null;\n","    } else keepOther=wordOther=null;\n"),
("live.call?.value?.bucket,live.other","live.call?.value?.bucket,!!live.call?.held,live.other"),
# the record: late and missing calls apart, money kept
("['take','cheaper','away','none'].includes(r.b) && (r.w===0||r.w===1)) ledgerRows[id]={d:r.d,b:r.b,w:r.w,v:Number.isSafeInteger(r.v)&&r.v>0?r.v:1};",
 "['take','cheaper','away','none','missing'].includes(r.b) && (r.w===0||r.w===1)) ledgerRows[id]={d:r.d,b:r.b,w:r.w,v:Number.isSafeInteger(r.v)&&r.v>0?r.v:1,\n            ...(Number.isFinite(r.m)?{m:r.m}:{}),...(r.k==='late'||r.k==='missing'?{k:r.k}:{})};"),
("    try { found=model.callRecord(reviews).rows; } catch { return rows; }\n",
 "    // k: none = the call within 2 s of the purchase, 'late' = first seen later, 'missing' = no call kept. Only the first counts.\n"
 "    try {\n      const all=model.callRecord(reviews);\n      found=[...all.rows,...(all.late||[]).map(r=>({...r,k:'late'})),...(all.missing||[]).map(r=>({...r,b:'missing',k:'missing'}))];\n    } catch { return rows; }\n"),
("      const old=rows[r.id], w=r.won?1:0;\n",
 "      let old=rows[r.id];\n      const w=r.won?1:0, rank=k=>k==='missing'?0:k==='late'?1:2;\n"
 "      // The purchase's own call may arrive after a late one (the observer's file). It takes the place; never the reverse.\n"
 "      if(old?.k && rank(r.k)>rank(old.k)) old=undefined;\n"),
("      else if(old.w!==w){ old.w=w; changed=true; }\n",
 "      else if(old.w!==w){ old.w=w; changed=true; }\n"
 "      const row=rows[r.id];\n"
 "      if(!old && r.k) row.k=r.k;\n"
 "      if(Number.isFinite(r.money) && row.m!==r.money){ row.m=r.money; changed=true; }\n"),
("if(c[r.b] && r.v===callVersion && (","if(c[r.b] && !r.k && r.v===callVersion && ("),
("    const older=Object.values(rows)","""    // Money beside the wins: a high share of small wins can still lose. Shown only when every counted trade has its money.
    const cash=['take','cheaper','away'].map(b=>{
      const x=Object.values(rows).filter(r=>r.b===b && !r.k && r.v===callVersion);
      return x.length && x.every(r=>Number.isFinite(r.m)) ? {take:'TAKE',cheaper:'CHEAPER',away:'AWAY'}[b]+' '+rupees(x.reduce((n,r)=>n+r.m,0)) : '';
    }).filter(Boolean).join(' · ');
    const mine=Object.values(rows).filter(r=>r.v===callVersion), late=mine.filter(r=>r.k==='late').length, none=mine.filter(r=>r.k==='missing'||!r.k&&r.b==='none').length;
    const left=[late?late+' first read late':'',none?none+' without a call':''].filter(Boolean).join(' · ');
    const older=Object.values(rows)"""),
("  function recordLine(s) {","  const rupees=n=>(n>0?'+':n<0?'−':'')+'₹'+Math.abs(Math.round(n)).toLocaleString('en-IN');\n  function recordLine(s) {"),
("The state is the call at the first reading after the fill. Kept","The state is the call within 2 seconds of the purchase. It never decided a trade. Kept"),
("`<span>${say(all)}</span><span","`<span>${say(all)}</span>${cash?`<span>after charges · ${cash}</span>`:''}<span"),
("· the call is unproven</em>`:'')+(older","· the call is unproven</em>`:'')+(left?`<span class=\"ins-call-today\">not counted: ${left}</span>`:'')+(older"),
])
edit('tests/live187_panel.cjs',[
("assert.ok(r.age<=E.CALL.age_s);\n","assert.ok(r.age>E.CALL.age_s);       // any kept reading shows its age\n"),
("       // age is shown from here\n","\n"),
("[E.CALL.hold_s,E.CALL.age_s],[5,2]","[E.CALL.hold_s,E.CALL.age_s],[5,0]"),
("won:false,total:st.fill.call.total}","won:false,total:st.fill.call.total,money:-812.5}"),
])
