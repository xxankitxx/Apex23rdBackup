(()=>{
  // The three rules of insights.css that speak of the header's link list: take them out of the loaded sheet and compare what
  // every element of the list computes and where it stands, with one link hidden and one link marked as the current place.
  const sheet=[...document.styleSheets].find(s=>/insights\.css/.test(s.href||''));
  const nav=document.querySelector('.jumps'), links=[...document.querySelectorAll('.jumps a')], a=links[1], b=links[2];
  const had=[a.hidden,b.getAttribute('aria-current')];
  a.hidden=true; b.setAttribute('aria-current','location');
  const props=['display','flexWrap','color','backgroundColor','rowGap','columnGap','justifyContent','paddingLeft','paddingRight','fontSize','fontWeight','lineHeight'];
  const snap=()=>[nav,nav.querySelector('.links'),...links,document.getElementById('liveJump')].map(e=>{const c=getComputedStyle(e),r=e.getBoundingClientRect();return props.map(p=>c[p]).join('|')+'|'+[r.left,r.top,r.width,r.height].map(x=>Math.round(x*10)/10).join(',');}).join('\n');
  const before=snap(), gone=[];
  for(let i=sheet.cssRules.length-1;i>=0;i--){const r=sheet.cssRules[i];
    if(r.selectorText && /\.jumps/.test(r.selectorText)){gone.push(r.selectorText+' { '+r.style.cssText+' } matches '+document.querySelectorAll(r.selectorText).length);sheet.deleteRule(i);}}
  const after=snap(), cur=getComputedStyle(b), hid=getComputedStyle(a);
  const out={width:innerWidth,liveJumpHidden:document.getElementById('liveJump').hidden,removed:gone.length,same:before===after,navWrap:getComputedStyle(nav).flexWrap,
    hiddenLink:hid.display,currentLink:cur.color+' on '+cur.backgroundColor};
  if(innerWidth===1366){out.rules=gone.reverse();let e=nav,o=[];while(e&&e!==document.body){o.push(e.tagName.toLowerCase()+(e.className?'.'+String(e.className).trim().split(/\s+/).join('.'):''));e=e.parentElement;}out.chain=o.join(' < ');}
  a.hidden=had[0]; had[1]==null?b.removeAttribute('aria-current'):b.setAttribute('aria-current',had[1]);
  return JSON.stringify(out);
})()
