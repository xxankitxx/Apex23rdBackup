// Builds the changed files by exact line changes; it stops if a line is not found exactly once. Use it when a .patch no longer fits.
//   node make_fix.mjs a|b|ab OUT SRC      a = show only, b = the switched place · OUT = folder to write (never the project) · SRC = apex/static as it stands
import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const H=path.dirname(fileURLToPath(import.meta.url)), what=process.argv[2]||'ab', out=process.argv[3]||'after';
const read=f=>fs.readFileSync(path.resolve(H,process.argv[4]||'orig',f),'utf8');
const put=(code,a,b)=>{const n=code.split(a).length-1;if(n!==1)throw Error(n+' x '+a.slice(0,80));return code.replace(a,()=>b);};
const nl=s=>s.includes('\r\n')?'\r\n':'\n', E={};
let L=read('insight-levels.js'), M=read('insight-model.js'), I=read('insights.js'), C=read('live-card.js');
E.L=nl(L);E.M=nl(M);E.I=nl(I);E.C=nl(C);
const x=(t,e)=>t.replace(/\n/g,e);
if(what.includes('a')){
  // ---- a. the held option and the other side of its strike, always on the screen; nothing counted
  L=put(L,x('  const desks=new Map();\n  function reset() { desks.clear(); }',E.L),x(`  const desks=new Map();
  // The held option and the other side of its strike, for the picture only: charts of their own, never read by the score.
  const shown=new Map(), SHOWN='shown:';
  function reset() { desks.clear(); shown.clear(); }`,E.L));
  L=put(L,'for(const d of [...desks.values(),...cross.values()]) d.hold=true;','for(const d of [...desks.values(),...cross.values(),...shown.values()]) d.hold=true;');
  L=put(L,x('    if (future) {\n      // Every level on the chart',E.L),x('    if (future || id.startsWith(SHOWN)) {\n      // Every level on the chart',E.L));
  L=put(L,'  function structure(s,side,now,source,more) {',x(`  // The next level on one side of a picture chart, calm enough to read: the first one five widths away (two per cent of the price), or the
  // nearest if there is none. It stays until the price is two widths through it (the rule for a break), and gives way to a nearer one that has stood for a minute.
  // "here": the price stands at it. Its record is that of its own side: support below, resistance above.
  function next(d,way) {
    const seen=d.seen??={}, beyond=z=>way*(z.p-d.px), from=far=>d.ladder.find(v=>beyond(v.z)>=far*d.w)?.z, first=from(5)??from(1), q=seen[way];
    if(!q?.z || !d.zones.includes(q.z) || beyond(q.z)<=-2*d.w) seen[way]={z:first,rival:null,since:d.t};
    else if(!first || beyond(first)>=beyond(q.z)) q.rival=null;
    else if(q.rival!==first) { q.rival=first; q.since=d.t; }
    else if(d.t-q.since>=60) seen[way]={z:first,rival:null,since:d.t};
    const z=seen[way].z, mine=x=>x.side===-way, held=z?z.reactions.filter(mine).length:0;
    return z ? {at:z.p,here:beyond(z)<=z.w,tested:held>0,held,failed:z.fails.filter(mine).length} : null;
  }
  // While a trade is held: its option and the other side of the same strike, inside the eight charts or not. Never empty: a missing
  // price keeps the last levels with their age, and a missing chart says why. A map only. Each chart begins as a copy of the scored
  // one before this second, so the scored charts keep exactly the history they have without it.
  function pair(s,source,now) {
    const p=s.pos;
    if(!p || !['CE','PE'].includes(p.rr) || !valid(p.strike)) return null;
    const sides=[p.rr,p.rr==='CE'?'PE':'CE'], ours=!p.expiry || p.expiry===s.w0, hard=[s.now.slice(0,10),s.w0,s.mode].join('/');
    const usable=ours && source?.marks && source.expiry===s.w0 && source.generation===s.reconnects && Number.isInteger(source.generation) && s.published_s-source.made<=3.5;
    for(const key of shown.keys()) if(!sides.some(rr=>key===p.strike+'|'+rr)) shown.delete(key);
    const read=rr=>{
      const key=p.strike+'|'+rr, px=usable?mark(s,source,key,now):null, token=SHOWN+key, scored=desks.get(key);
      let d=shown.get(key)||null;
      // Left from an earlier trade or another day: begin again from the scored chart.
      if(d && (d.hard!==hard || now-d.t>HORIZON || scored?.hard===hard && scored.t>d.t+5)){ shown.delete(key); d=null; }
      if(px){
        if(!d && scored) d=structuredClone(scored);
        if(d) desks.set(token,d);
        try{ d=observe(s,now-Math.floor(s.published_s)+Math.floor(source.marks[key][1]),px,token); shown.set(key,d); }
        finally{ desks.delete(token); }
      }
      return {strike:p.strike,side:rr,price:d?d.px:null,age:d?Math.max(0,now-d.t):null,above:d?next(d,1):null,below:d?next(d,-1):null,
        why:d?null:ours?'waiting for a price':'other expiry, no chart'};
    };
    return {own:read(sides[0]),other:read(sides[1])};
  }
  function structure(s,side,now,source,more) {`,E.L));
  L=put(L,'    const record={sigma15:sigma};',x('    const record={sigma15:sigma};\n    const held2=pair(s,source,now);',E.L));
  L=put(L,'tone:b.tone})),tables,record,ruler};','tone:b.tone})),tables,record,ruler,...(held2?{pair:held2}:{})};');
  // the page hands the pair to the card, with its age, as it does the futures map
  I=put(I,"['tilt',rows[5]?.facts?.tilt]]) if(v) m[k]={v,at};","['tilt',rows[5]?.facts?.tilt],\n      ['pair',s.pos&&(rows[4]?.facts?.pair||a.rows?.[4]?.facts?.pair)]]) if(v) m[k]={v,at};");
  I=put(I,'levels:has?mem(m.levels):null,',"levels:has?(p&&m.pair?{price:null,above:null,below:null,line:'',ageMs:null,...mem(m.levels),pair:mem(m.pair)}:mem(m.levels)):null,");
  // the card: one more line under the futures levels while a trade is held
  C=put(C,"    const day1 = num(t?.today?.rs)",x(`    // Held: the next level above and below for the option itself and for the other side of its strike, in rupees. ● = has held before, ○ = has not.
    // "at" = the price stands at that level. Paise only within a rupee of a level, and then for both, so that no level seems to be the price.
    const two1 = held && !over ? lv?.pair : null, one = q => {
      if (!q) return ''; const name = q.side === 'CE' ? 'CALL' : 'PUT'; if (!num(q.price)) return \`\${name} \${txt(q.why) || 'waiting'}\`;
      const next = [['▲', q.above], ['▼', q.below]].filter(x => num(x[1]?.at)), fine = x => q.price < 20 || Math.abs(x - q.price) < 1, say = (x, f) => f ? +x.toFixed(1) : Math.round(x);
      return [name, say(q.price, q.price < 20 || next.some(x => fine(x[1].at))), ...next.map(([w, l]) => (l.here ? 'at ' : w) + say(l.at, fine(l.at)) + (l.tested ? '●' : '○')), num(q.age) && q.age >= LIM.say ? '(' + ago(q.age) + ')' : ''].filter(Boolean).join(' ');
    };
    const opt = two1 ? [one(two1.own), one(two1.other)].filter(Boolean).join(' · ') : '';
    const day1 = num(t?.today?.rs)`,E.C));
  C=put(C,"room || (lv ? 'No level near' : 'Waiting for the levels')","room || (lv && (num(lv.price) || !lv.pair) ? 'No level near' : 'Waiting for the levels')");
  C=put(C,"more: over ? '' : age.slice(3), tone: '', tip: txt(lv?.line) },","more: over ? '' : [opt, age.slice(3)].filter(Boolean).join(' · '), long: !!opt, tone: '', tip: [txt(lv?.line), opt && 'Below it the option you hold and the other side of its strike: price, next level above and below, in rupees. ● has held before, ○ has not. In brackets: how old that price is.'].filter(Boolean).join(' · ') },");
}
if(what.includes('b')){
  // ---- b. a lasting place among the eight, behind a switch that stands at today's behaviour
  L=put(L,"      for(const rr of ['CE','PE']) for(const step of [0,1,2,-1]) premium((s.atm+(rr==='CE'?-50:50)*step)+'|'+rr,rr,true);"+E.L,'');
  L=put(L,"      if(held && !active.has(held)) premium(held,p.rr,false);",x(`      const eight=['CE','PE'].flatMap(rr=>[0,1,2,-1].map(step=>[s.atm+(rr==='CE'?-50:50)*step,rr]));
      // Switch in insight-model.js. On: a held option outside the eight takes the place of the chart of its own kind farthest from it.
      // Still eight charts and 40 parts of 100, never a ninth. Off: it is shown and not counted, as before.
      if(held && window.ApexSwitches?.HELD_KEEPS_PLACE===true && !eight.some(([k,rr])=>k===p.strike && rr===p.rr)){
        const own=eight.filter(e=>e[1]===p.rr).sort((a,b)=>Math.abs(b[0]-p.strike)-Math.abs(a[0]-p.strike));
        eight[eight.indexOf(own[0])]=[p.strike,p.rr];
      }
      for(const [k,rr] of eight) premium(k+'|'+rr,rr,true);
      if(held && !active.has(held)) premium(held,p.rr,false);`,E.L));
  M=put(M,'    REPEATED_OI_POLL_REPAIR: false',x("    HELD_KEEPS_PLACE: false,         // recommended false: true lets a held option outside the eight charts take one of their places\n    REPEATED_OI_POLL_REPAIR: false",E.M));
  // Another patch may have added a switch of its own before this one: add to the list as it stands, and count on.
  const list=/const STANDS=\{[^}]*\}/.exec(M)[0], more1={five:'six',six:'seven',seven:'eight',eight:'nine'}, said=/All (five|six|seven|eight) stand here/.exec(M);
  M=put(M,list,list.slice(0,-1)+',HELD_KEEPS_PLACE:false}'); M=put(M,said[0],'All '+more1[said[1]]+' stand here');
}
const dir=path.join(H,out,'apex','static'); fs.mkdirSync(dir,{recursive:true});
for(const [f,t] of [['insight-levels.js',L],['insight-model.js',M],['insights.js',I],['live-card.js',C]]) fs.writeFileSync(path.join(dir,f),t);
console.log('built',what,'line ends',JSON.stringify(E));
