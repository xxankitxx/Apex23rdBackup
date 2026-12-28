p="D:/ApexOptions/apex/static/folds.js"; s=open(p,encoding="utf-8",newline="").read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
rep("// 3. Straddle watch opens by itself once on an expiry day.\n","// 3. Straddle watch opens by itself once on an expiry day.\n// 4. The strip under the header: the red warning and the BOUGHT / SOLD line are each one line, side by side, with nothing cut.\n")
rep("  document.addEventListener('apex:view', figures);\n","""  // A line that is too long for the strip gives up whole parts, never half a word: first its time and lots, then its last sentences,
  // and at worst everything but its heading. The whole text is its tooltip.
  const flash = $('tradeflash'), warning = $('stale');
  let whole = '';
  function fit() {
    const main = flash.querySelector('span'), small = flash.querySelector('small');
    if (flash.hidden || !main || !small) return;
    const over = () => flash.scrollWidth > flash.clientWidth;
    main.textContent = whole; small.hidden = false;
    small.hidden = over();
    for (const part = whole.split(/(?<=[.;]) /); over() && part.length;) { part.pop(); main.textContent = part.join(' ').replace(/[.;]$/, ''); }
  }
  if (flash && warning && typeof MutationObserver !== 'undefined') {
    new MutationObserver((list) => {
      if (list.some((x) => x.type === 'childList')) { whole = flash.querySelector('span')?.textContent || ''; flash.title = [...flash.children].map((n) => n.textContent).filter(Boolean).join(' · '); }
      fit();
    }).observe(flash, { childList: true, attributes: true, attributeFilter: ['hidden'] });
    new MutationObserver(fit).observe(warning, { childList: true, attributes: true, attributeFilter: ['hidden'] });
    window.addEventListener('resize', fit);
  }

  document.addEventListener('apex:view', figures);
""")
open(p,"w",encoding="utf-8",newline="").write(s)
