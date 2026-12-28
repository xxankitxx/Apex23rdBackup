// Verifier page_v, P4: rows with the installed markup and classes, put into the installed list #ev; measure the tag box.
(function(){
  function go(){
    var out={vw:innerWidth,vh:innerHeight,rows:[]};
    try{
      document.querySelectorAll('details').forEach(function(d){d.open=true;});
      var ev=document.getElementById('ev');out.hasEv=!!ev;
      var c=document.createElement('canvas').getContext('2d');
      c.font='700 12px "Chakra Petch", monospace';var w1=c.measureText('NO RULES SELL 0123').width;
      c.font='700 12px monospace';var w2=c.measureText('NO RULES SELL 0123').width;
      out.chakraPetchLoaded=Math.abs(w1-w2)>0.01;
      var words=[['RAW-ENTRY','No rules · buy'],['RAW-EXIT','No rules · sell'],['RAW-ENTRY','No rules buy'],['RAW-EXIT','No rules sell'],['RAW-ENTRY','RAW bought'],['RAW-EXIT','RAW sold'],['PREMIUM','Holding up'],['ENTRY','Bought'],['SPIKE','Straddle spike']];
      words.forEach(function(p){var li=document.createElement('li');li.className=p[0];
        li.innerHTML='<span class="t">10:00:13</span><span class="k">'+p[1]+'</span><span>row put in by the verifier</span>';ev.prepend(li);
        var s=li.querySelector('.k'),cs=getComputedStyle(s),r=document.createRange();r.selectNodeContents(s.firstChild);
        out.rows.push({word:p[1],needs:s.scrollWidth,has:s.clientWidth,textPx:+r.getBoundingClientRect().width.toFixed(2),cut:s.scrollWidth>s.clientWidth,font:cs.fontWeight+' '+cs.fontSize,spacing:cs.letterSpacing,cols:getComputedStyle(li).gridTemplateColumns,overflow:cs.textOverflow});});
    }catch(e){out.err=String(e);}
    var pre=document.createElement('pre');pre.id='pv_out';pre.textContent='PVOUT'+JSON.stringify(out)+'PVEND';document.body.appendChild(pre);
  }
  if(document.readyState==='complete')setTimeout(go,1500);else addEventListener('load',function(){setTimeout(go,1500);});
})();
