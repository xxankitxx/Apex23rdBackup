exec(open('e1.py',encoding='utf8').read().split("sub('insight-model.js'")[0])
import re
sub('dashboard-health.js',[
("['insight-flows.js',window.ApexFlows],","['insight-flows.js',window.ApexFlows],['panel-state.js',window.PanelState],"),
("['style','insights','twins','session-panel']","['style','panel-state','insights','twins','session-panel']"),
("a.score!=null?a.grade:a.coverage>=thin?'Observed","a.score!=null?word(a.grade):a.coverage>=thin?'Observed"),
("    // Mirrors insights.js exactly:","    const word=window.ApexEvidence?.gradeWord||(g=>g);\n    // Mirrors insights.js exactly:"),
("gate:!a?'':a.score!=null?a.grade:","gate:!a?'':a.score!=null?word(a.grade):"),
("Math.abs(r.value)<.005?'quiet':sig(","Math.abs(r.value)<.005?window.heldSellerWord?.(r)||'quiet':sig("),
("    const original=c?.original||$('liveEvidence')?.hidden;\n    const collapsed=!$('marketEvidence')?.open;\n","""    // The live card stands outside every fold: it is checked whether the scores below are open, folded or put away.
    const live=$('liveCard'), tucked=n=>!!n?.closest?.('details:not([open])');
    const original=!live&&(c?.original||$('liveEvidence')?.hidden);
    const collapsed=!live&&!$('marketEvidence')?.open;
"""),
("    const call=$('insCall'), folded=$('insDetails')?.open===false;\n","""    const call=live||$('insCall'), folded=$('insDetails')?.open===false||!!live&&(!$('marketEvidence')?.open||tucked($('marketEvidence'))||!!$('liveEvidence')?.hidden);
"""),
("    const part=q=>call?.querySelector?.(q), want=c.total, txt=n=>n?.textContent?.trim()??'';\n","""    const part=q=>call?.querySelector?.(q), txt=n=>n?.textContent?.trim()??'';
    // With the card: the page's own view() says what must stand there (insights.js), marked by three data-live names.
    let v=null; try{ v=live?window.ApexInsights?.view?.():null; }catch{ /* no view: nothing can be verified */ }
    const mine=v&&v.held===c.holding&&(!c.holding||v.key!==null&&v.strike===c.publication.pos.strike&&v.side===c.publication.pos.rr);
    const want=!live?c.total:!mine?null:{none:v.answered<(window.ApexEvidence?.CALL?.min??3),badge:v.word,value:v.shown,
      count:v.answered+' of '+v.possible,leg:v.strike+' '+(v.side==='CE'?'CALL':'PUT')};
"""),
("    const callParts=['.ins-call-badge','.ins-call-total b','.ins-call-count b','.ins-call-count small'].map(part);\n    const callRight=!!want && (","""    const callParts=(live?['[data-live="word"]','[data-live="total"]','[data-live="leg"]']:['.ins-call-badge','.ins-call-total b','.ins-call-count b','.ins-call-count small']).map(part);
    const callRight=live ? !!want && txt(callParts[0])===want.badge && txt(callParts[1])===want.value && txt(callParts[2]).toUpperCase().includes(want.leg) :
      !!want && ("""),
("callParts.every(shown);\n    const painted","callParts.every(n=>shown(n)||live&&n===callParts[0]&&want.badge==='');\n    const painted"),
("    const heldShown=!c.holding || ","    const heldShown=!c.holding || !!live&&tucked($('heldcard')) || "),
("    const peerParts=peers==='complete'","    const peerFolded=!!live&&tucked(peer);\n    const peerParts=peers==='complete'"),
("c.holding?'Peers '+(peerShown?peers:'unavailable')","c.holding?(peerFolded?'Peers '+peers+' · folded':'Peers '+(peerShown?peers:'unavailable'))"),
("c.holding&&(!peerShown||peers!=='complete'));","c.holding&&(!peerShown&&!peerFolded||peers!=='complete'));"),
("c.t-observer.at>2.2;","c.t-observer.at>4.5;   // it writes about every 2 s: one late write is not a fault"),
])
f=R+'insights.css'; b=open(f,encoding='utf8',newline='').read()
b=re.sub(r"\.ins-call-meter s \{.*\n(\.ins-pips.*\n)+\.ins-thin,.*\n\.ins-thin \{.*\n","",b)
b=re.sub(r"\.sale-line.*\n","",b).replace(".pos-call[hidden], .sale-line[hidden]",".pos-call[hidden]")
b=b.replace(".ins-call-chips .off { opacity:.5; }",".ins-call-chips .off { background:none; border:1px dashed #5b7687; }")
b=b.replace("""#insHow, #insDetails { border-top""","""/* Three small pictures on the cards (docs/194 part 9): levels, open interest added, wing tilt. A word stands beside each. */
.ins-fig { display:block; margin:6px 0 0; font-style:normal; }
.ins-fig svg { display:block; width:100%; max-width:230px; height:auto; }
.ins-fig text { font:600 13px var(--num); fill:#d6e5ee; }
.ins-fig .ax { stroke:#5b7687; stroke-width:1.5; } .ins-fig .on { fill:#8fd3ff; stroke:#8fd3ff; stroke-width:2; } .ins-fig .off { fill:none; stroke:#8fd3ff; stroke-width:2; }
.ins-fig .px { stroke:#ffffff; stroke-width:3; } .ins-fig .c { fill:#f0b45a; } .ins-fig .p { fill:#7fb7ff; }
.ins-fig .fresh { fill:#5ee6ae; } .ins-fig .late { fill:none; stroke:#b7cbd9; stroke-width:2; } .ins-fig .bar { stroke:#d6e5ee; stroke-width:3; }
#insHow, #insDetails { border-top""",1)
open(f,'w',encoding='utf8',newline='').write(b)
sub('insights.js',[
("<summary><span>${factors[i]}</span><b>—</b><small></small></summary>","<summary><span>${factors[i]}</span><b>—</b><small></small>${i>2?'<em class=\"ins-fig\"></em>':''}</summary>"),
("  // Badges first, then bounded tables.","""  // The small picture on a card. `r` is the row of insight-model.js; its words stand in the card's own line.
  function figure(r) {
    const f=r.facts, box=(h,say,inner)=>`<svg viewBox="0 0 230 ${h}" role="img" aria-label="${esc(say)}"><title>${esc(say)}</title>${inner}</svg>`;
    if(r.id==='structure' && f?.ruler){
      const x=f.ruler, dot=(v,y)=>v?`<circle cx="14" cy="${y}" r="6" class="${v.tested?'on':'off'}"/><text x="30" y="${y+5}">${esc(Math.round(v.at))} · ${Math.round(v.away)} away${v.tested?'':' · untested'}</text>`:`<text x="30" y="${y+5}">no level near</text>`;
      return box(84,x.line+'. Solid dot: tested. Hollow dot: not tested yet.',`<line x1="14" y1="12" x2="14" y2="72" class="ax"/>${dot(x.above,12)}<line x1="4" y1="42" x2="24" y2="42" class="px"/><text x="30" y="47">${esc(x.price.toFixed(1))} now</text>${dot(x.below,72)}`);
    }
    if(r.id==='position' && f?.oi){
      const x=f.oi, top=Math.max(Math.abs(x.calls),Math.abs(x.puts),1), lakh=n=>(n>0?'+':n<0?'−':'')+(Math.abs(n)/1e5).toFixed(1)+' L';
      const bar=(n,y,c,label)=>{const w=Math.abs(n)/top*45;return `<text x="0" y="${y+11}">${label}</text><rect x="${n<0?95-w:95}" y="${y}" width="${w.toFixed(1)}" height="12" class="${c}"/><text x="150" y="${y+11}">${lakh(n)}</text>`;};
      return box(44,x.line,`<line x1="95" y1="0" x2="95" y2="42" class="ax"/>${bar(x.calls,3,'c','Calls')}${bar(x.puts,26,'p','Puts')}<circle cx="218" cy="21" r="5" class="${x.ageS>90?'late':'fresh'}"/>`);
    }
    if(r.id==='sellers' && f?.tilt){
      const w=f.tilt.way, lean=d=>`<line x1="20" y1="${20+d}" x2="90" y2="${20-d}" class="bar"/>`;
      return box(40,f.tilt.line,`<path d="M55 22 l-7 14 h14 z" class="on"/>${w==='split'?lean(9)+lean(-9):lean(w==='for'?9:w==='against'?-9:0)}<text x="104" y="25">${{split:'unclear',level:'level',for:'your way',against:'against'}[w]}</text>`);
    }
    return '';
  }
  // Badges first, then bounded tables."""),
("const scope=r.face||r.scope ? (r.face||r.scope)+' · ' : '';","const said=r.id==='structure'&&r.facts?.ruler?.line||r.face||r.scope, scope=said ? said+' · ' : '';\n      const fig=c.querySelector('.ins-fig'), drawn=fig?figure(r):'';\n      if(fig && (drawn || r.quality || !fig._html)) set(fig,drawn);"),
])
