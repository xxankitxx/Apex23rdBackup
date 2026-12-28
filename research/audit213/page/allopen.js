(async()=>{
 document.querySelectorAll('details').forEach(d=>d.open=true);
 await new Promise(r=>setTimeout(r,6000));
 const out={details:document.querySelectorAll('details').length,cut:[],words:{},small:[],nan:[]};
 const txt=document.body.innerText;
 const RE={CE_PE:/\b\d{5} ?(CE|PE)\b/g,bare_CE_PE:/(^|[^A-Za-z])(CE|PE)(?=[^A-Za-z]|$)/g,rule_price:/rule(?:'s)? price/gi,top_quote:/top quote/gi,account_paid:/account paid/gi,RAW:/\bRAW\b/g,candidate:/candidate/gi,doc:/\bdoc(?:ument)?s? ?\d{2,3}\b/gi,conductor:/conductor/gi,gross:/gross P&L/gi,dev:/\b(undefined|null|NaN|handoff|shm|JSON|observer|ipc|worker|payload|schema|stale)\b/gi};
 for(const [k,re] of Object.entries(RE)){const m=txt.match(re);if(m){const c={};for(const x of m)c[x.trim()]=(c[x.trim()]||0)+1;out.words[k]=[m.length,c];}}
 const where=(re)=>{const hits=[];const tw=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while((n=tw.nextNode())&&hits.length<12){if(re.test(n.nodeValue)){const e=n.parentElement;if(e&&e.getClientRects().length&&!/^(SCRIPT|STYLE)$/.test(e.tagName)){const sec=e.closest('section,details,aside');hits.push([(sec&&(sec.id||sec.className))||'',n.nodeValue.trim().slice(0,110)]);}}re.lastIndex=0;}return hits;};
 out.where={CE_PE:where(/\b\d{5} ?(CE|PE)\b/),bare:where(/(^|[^A-Za-z])(CE|PE)(?=[^A-Za-z]|$)/),rule_price:where(/rule(?:'s)? price/i),RAW:where(/\bRAW\b/),NaN:where(/\bNaN\b|undefined/),doc:where(/\bdoc(?:ument)?s? ?\d{2,3}\b/i),conductor:where(/conductor/i),candidate:where(/candidate/i)};
 for(const e of document.querySelectorAll('body *')){if(!e.getClientRects().length)continue;const s=getComputedStyle(e);
  if((s.textOverflow==='ellipsis'||s.overflowX==='hidden')&&e.scrollWidth>e.clientWidth+1&&e.children.length<3&&(e.innerText||'').trim()&&!/lc-sr|sr-only/.test(e.className)){out.cut.push([e.id||String(e.className).slice(0,40),(e.innerText||'').trim().replace(/\s+/g,' ').slice(0,70),e.scrollWidth,e.clientWidth,s.textOverflow]);if(out.cut.length>60)break;}}
 const tw=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;const seen=new Set();
 while(n=tw.nextNode()){const t=n.nodeValue.trim();if(!t)continue;const e=n.parentElement;if(!e||/^(SCRIPT|STYLE|OPTION)$/.test(e.tagName)||!e.getClientRects().length)continue;const fs=parseFloat(getComputedStyle(e).fontSize);if(fs<11.95){const k=(e.className||e.tagName)+'|'+fs;if(!seen.has(k)){seen.add(k);const sec=e.closest('section,details,aside');out.small.push([+fs.toFixed(2),t.slice(0,40),e.id||String(e.className).slice(0,40)||e.tagName,(sec&&(sec.id||sec.className))||'']);}}}
 out.docH=document.documentElement.scrollHeight;out.docW=document.documentElement.scrollWidth;
 return out;})()
