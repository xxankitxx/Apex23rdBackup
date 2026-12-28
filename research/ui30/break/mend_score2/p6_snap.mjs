// Item 6: what the header's link list computes and where it stands, as one line per width (one link hidden, one current).
export default async ({js,shot,size,sleep,nav,log})=>{
  for(const [w,h] of [[1920,1080],[1366,768],[1280,720],[820,900]]){
    await size(w,h);await nav('http://127.0.0.1:8872/?scenario=held_win&warm=60',true);await sleep(1800);
    log(w+' '+await js(`(()=>{const nav=document.querySelector('.jumps'),links=[...document.querySelectorAll('.jumps a')];links[1].hidden=true;links[2].setAttribute('aria-current','location');
      const props=['display','flexWrap','color','backgroundColor','rowGap','columnGap','justifyContent','paddingLeft','paddingRight','fontSize','fontWeight','lineHeight'];
      const s=[nav,nav.querySelector('.links'),...links,document.getElementById('liveJump'),document.querySelector('header.bar')].map(e=>{const c=getComputedStyle(e),r=e.getBoundingClientRect();return props.map(p=>c[p]).join('|')+'|'+[r.left,r.top,r.width,r.height].map(x=>Math.round(x*10)/10).join(',');}).join(';');
      let h=0;for(const ch of s)h=(h*31+ch.charCodeAt(0))>>>0;return h+' rules with .jumps in insights.css: '+[...[...document.styleSheets].find(x=>/insights\\.css/.test(x.href||'')).cssRules].filter(r=>/\\.jumps/.test(r.selectorText||'')).length+' · len '+s.length;})()`));
  }
};
