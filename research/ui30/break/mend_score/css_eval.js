(()=>{
  const sheet=[...document.styleSheets].find(s=>/insights\.css/.test(s.href||''));
  const props=['paddingLeft','paddingRight','paddingTop','paddingBottom','fontSize','fontWeight','lineHeight','width','height','columnGap','rowGap','justifyContent','flexWrap','display'];
  const els=()=>[document.querySelector('.jumps'),...document.querySelectorAll('.jumps a'),document.getElementById('liveJump')];
  const snap=()=>els().map(e=>{const c=getComputedStyle(e),r=e.getBoundingClientRect();return props.map(p=>c[p]).join('|')+'|'+[r.left,r.top,r.width,r.height].map(x=>Math.round(x*10)/10).join(',');}).join('\n');
  const before=snap(),gone=[];
  for(const m of [...sheet.cssRules].filter(r=>r instanceof CSSMediaRule))
    for(let i=m.cssRules.length-1;i>=0;i--){const r=m.cssRules[i];
      if(/liveJump/.test(r.selectorText||'')){gone.push((matchMedia(m.media.mediaText).matches?'ON  ':'off ')+m.media.mediaText+' { '+r.selectorText+' } matches '+document.querySelectorAll(r.selectorText).length);m.deleteRule(i);}}
  const after=snap();
  return JSON.stringify({width:innerWidth,liveJumpHidden:document.getElementById('liveJump').hidden,links:document.querySelectorAll('.jumps a').length,removed:gone.length,active:gone.filter(g=>g.startsWith('ON')).length,same:before===after,
    select:before.split('\n').pop(),rules:innerWidth===1536?gone.reverse():undefined});
})()
