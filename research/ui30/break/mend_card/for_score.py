"""For the owner of insights.js (group score). The mender of the card may not change that file; these are the exact replacements that give the card its values.
py -3.13 for_score.py ROOT     ROOT = a copy of the tree (tried on research/ui30/break/mend_card/copy), never run by me on D:/ApexOptions.
137  while flat: what buying and selling the candidate now would cost (the observer's sweep of the asks and of the bids for the whole quantity, charges in and out).
     The card (live-card.js, installed) prints view().cost.inOut in the place of "No money in a trade"; without this change it prints the old words.
K2-8 the line about the stocks gets its own age; the card prints view().stocks.ageMs when it is there, until then the age of the score."""
import sys, os
R = sys.argv[1].rstrip('/'); p = os.path.join(R, 'apex/static/insights.js'); s = open(p, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'
PAIRS = [
 # 137, in note(): after the cost of the held trade
 ("even:r.basisKind==='account'&&r.even>0?r.even:null,est:r.fillIn!=='sweep'};   // even: the sale price that gives the money back; est: bought at the best offer, not at a walk through the visible ones\n",
  "even:r.basisKind==='account'&&r.even>0?r.even:null,est:r.fillIn!=='sweep'};   // even: the sale price that gives the money back; est: bought at the best offer, not at a walk through the visible ones\n"
  "    else if(!p){   // flat: what getting in and out of this option now would cost, the observer's walk through the asks and the bids for the whole quantity\n"
  "      const c=frame?.pack?.analysis?.rows?.find?.(x=>x?.k===a.strike+'|'+a.side);\n"
  "      m.cost=c && Number.isFinite(c.netRs) && c.netRs<0 && c.q>0 ? {inOut:Math.round(-c.netRs*100)/100,units:c.q} : null;\n"
  "    }\n"),
 # 137, in viewNow(): the flat figure only while the score is live
 ("      cost:has&&p&&m.cost?m.cost:null,", "      cost:has&&m.cost&&(p?m.cost.rs!=null:m.cost.inOut!=null&&state1==='live')?m.cost:null,"),
 # K2-8, in viewNow(): the age of each small line beside its words
 ("    const said1=(k,none)=>({line:has&&old<=OLD_S&&m.lines[k]&&age(m.lines[k].at)<=OLD_S?m.lines[k].v:none});",
  "    const said1=(k,none)=>{const on=has&&old<=OLD_S&&m.lines[k]&&age(m.lines[k].at)<=OLD_S;return {line:on?m.lines[k].v:none,ageMs:on?Math.round(1000*age(m.lines[k].at)):null};};"),
]
for a, b in PAIRS:
    a, b = a.replace('\n', nl), b.replace('\n', nl)
    if b in s: continue
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
open(p, 'w', encoding='utf-8', newline='').write(s); print('ok', p)
