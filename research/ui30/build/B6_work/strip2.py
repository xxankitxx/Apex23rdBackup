p='strip_check.mjs'; s=open(p,encoding='utf-8',newline='').read().replace('\r\n','\n')
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
rep(" o.name=(document.querySelector('#liveCard')?.innerText||'').split('\\\\n').slice(0,4).join(' / ');",""" const nm=document.querySelector('#liveCard .lc-name');o.name=nm?.textContent||'';
 if(!nm||!nm.textContent.trim())bad.push('no book name');else for(const w of words(nm))for(const [x,y] of [[w.r[0]+2,w.r[1]+3],[(w.r[0]+w.r[2])/2,(w.r[1]+w.r[3])/2],[w.r[2]-2,w.r[3]-3]]){const t=document.elementFromPoint(x,y);if(!t||!nm.contains(t)&&!t.contains(nm))bad.push('book name covered by '+(t?.id||t?.className||'nothing'));}
""")
rep("""const o=await js(`(()=>{const b=document.getElementById('stale');${w?`b.textContent=${JSON.stringify(w)};b.hidden=false;`:`b.hidden=true;b.textContent='';`}${f?FLASH[f]:`document.getElementById('tradeflash').hidden=true`};return new Promise(r=>queueMicrotask(()=>setTimeout(()=>r(${LOOK}),0)));})()`);""",
"""const o=await js(`(()=>{${pin(w)};${f?FLASH[f]:`document.getElementById('tradeflash').hidden=true`};return Promise.resolve().then(()=>0).then(()=>${LOOK});})()`);""")
rep("let fails=0;","""// the page writes the warning anew every 250 ms: a made-up one is pinned while it is measured
const pin=w=>`(()=>{const b=document.getElementById('stale');delete b.hidden;delete b.textContent;b.textContent=${JSON.stringify(w||'')};b.hidden=${!w};${w?`Object.defineProperty(b,'hidden',{configurable:true,get:()=>false,set(){}});Object.defineProperty(b,'textContent',{configurable:true,get:()=>${JSON.stringify(w)},set(){}});`:''}})()`;
let fails=0;""")
rep("""await js(`(()=>{const b=document.getElementById('stale');b.textContent=${JSON.stringify(WARN[1])};b.hidden=false;${FLASH.win}})()`);""","""await js(`(()=>{${pin(WARN[1])};${FLASH.win}})()`);""")
rep("""await js(`document.getElementById('stale').hidden=true;document.getElementById('tradeflash').hidden=true`);}""","""await js(`(()=>{${pin(null)};document.getElementById('tradeflash').hidden=true})()`);}""")
rep("  for(const z of sizes.split(',')){await size(z);const base","""  if(sc==='sale'){                                      // the recorded sale: the flash comes from the page's own code, measured on every frame
    await js(`(()=>{const old=tapeSound;window.tapeSound=s=>{s.events=[...(s.pos?[{t:s.pos.time_in,k:'ENTRY',x:'BUY '+s.pos.strike+' '+s.pos.rr+' via '+s.pos.src}]:[]),...(s.trades||[]).flatMap(t=>[{t:t.time_out,k:'EXIT',x:'SELL '+t.strike+' '+t.rr+' via '+t.src+'. = '+(t.pnl_pts<0?'-':'+')+Math.abs(t.pnl_pts)+' pts · account after charges ₹'+(t.net_rs<0?'-':'+')+Math.abs(t.net_rs??t.pnl_rs).toLocaleString('en-IN')},{t:t.time_in,k:'ENTRY',x:'BUY '+t.strike+' '+t.rr+' via '+t.src}])];old(s);};
      window.__w={n:0,flash:0,bad:{},names:{},tops:{},texts:{}};const go=()=>{const o=${LOOK};const w=window.__w;w.n++;if(o.tradeflash){w.flash++;w.texts[o.tradeflash.text]=(w.texts[o.tradeflash.text]||0)+1;}for(const b of o.bad)w.bad[b]=(w.bad[b]||0)+1;const c=document.querySelector('#liveCard .lc-own')?.textContent;w.names[c+' / '+o.name]=(w.names[c+' / '+o.name]||0)+1;w.tops[o.card[1]]=(w.tops[o.card[1]]||0)+1;requestAnimationFrame(go);};go();})()`);
    for(let i=0;i<900;i++){await sleep(200);if(await js('window.__w.flash>0'))break;}
    await sleep(2500);const p=await send('Page.captureScreenshot',{format:'png'});if(pre)fs.writeFileSync(`${here}/${pre}_${sizes.split(',')[0]}.png`,Buffer.from(p.data,'base64'));await sleep(12500);
    const w=await js('window.__w');console.log(sizes.split(',')[0],'SALE',JSON.stringify(w,null,1));if(Object.keys(w.bad).length||!w.flash||Object.keys(w.tops).length>1)fails++;
  }else for(const z of sizes.split(',')){await size(z);const base""")
open(p,'w',encoding='utf-8',newline='').write(s)
