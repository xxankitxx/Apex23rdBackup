// Verifier page_v, P6: every shown text under 12 px, and the body's colours.
(function(){function go(){var out={small:[],sizes:{}};try{var tw=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),nd,seen={};
 while(nd=tw.nextNode()){var t=nd.nodeValue.replace(/\s+/g,' ').trim();if(!t)continue;var e=nd.parentElement;if(!e||/^(SCRIPT|STYLE)$/.test(e.tagName))continue;
  var r=document.createRange();r.selectNodeContents(nd);var b=r.getBoundingClientRect();if(!(b.width>0&&b.height>0))continue;var fs=parseFloat(getComputedStyle(e).fontSize);
  out.sizes[fs]=(out.sizes[fs]||0)+1;if(fs<11.95){var k=e.className+'|'+fs;if(!seen[k]){seen[k]=1;out.small.push([fs,t.slice(0,60),e.className||e.tagName]);}}}
 var cs=getComputedStyle(document.body);out.bodyBg=cs.backgroundColor;out.bodyInk=cs.color;out.h1=(document.querySelector('h1')||{}).textContent;
 out.words=(document.body.innerText.match(/[^\n]*(handoff|Frames|µs|Doc 210|frame)[^\n]*/gi)||[]).slice(0,8);}catch(e){out.err=String(e);}
 var pre=document.createElement('pre');pre.id='pv_out';pre.textContent='PVOUT'+JSON.stringify(out)+'PVEND';document.body.appendChild(pre);}
 if(document.readyState==='complete')setTimeout(go,300);else addEventListener('load',function(){setTimeout(go,300);});})();
