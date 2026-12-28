(()=>{document.querySelectorAll('details').forEach(d=>d.open=true);const ev=document.getElementById('ev');const out={has:!!ev,rows:ev?ev.children.length:0,kinds:{},test:[]};
if(!ev)return out;for(const li of ev.children){out.kinds[li.className]=(out.kinds[li.className]||0)+1;}
ev.scrollIntoView();
for(const [k,word] of [['RAW-ENTRY','No rules buy'],['RAW-EXIT','No rules sell'],['RAW-EXIT','No rules · sell'],['RAW-ENTRY','No rules · buy'],['SPIKE','Straddle spike']]){const li=document.createElement('li');li.className=k;li.innerHTML='<span class="t">10:00:13</span><span class="k">'+word+'</span><span>test row of the auditor</span>';ev.prepend(li);const s=li.querySelector('.k');const r=s.getBoundingClientRect();out.test.push({k,word,scrollW:s.scrollWidth,clientW:s.clientWidth,boxW:Math.round(r.width),cut:s.scrollWidth>s.clientWidth,font:getComputedStyle(s).fontSize+' '+getComputedStyle(s).fontFamily.slice(0,30),col:getComputedStyle(li).gridTemplateColumns});}
return out;})()
