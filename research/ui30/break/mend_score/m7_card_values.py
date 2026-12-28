"""K2-8 and row 137: two values the installed card reads from the view (live-card.js 144, 182). py -3.13 m7_card_values.py ROOT
After research/ui30/break/mend_card/for_score.py, with two things more: an unknown age stays unknown, and the cost of a
round trip is taken only from an observer packet that is at most LEND_S old."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
S = sys.argv[1].rstrip('/') + '/apex/static/'
sub(S + 'insights.js', [
 ("even:r.basisKind==='account'&&r.even>0?r.even:null,est:r.fillIn!=='sweep'};   // even: the sale price that gives the money back; est: bought at the best offer, not at a walk through the visible ones\n",
  "even:r.basisKind==='account'&&r.even>0?r.even:null,est:r.fillIn!=='sweep'};   // even: the sale price that gives the money back; est: bought at the best offer, not at a walk through the visible ones\n"
  "    // docs/194 row 137: without a trade, what getting in and out of the shown option now would cost: the observer's walk through the\n"
  "    // offers and the bids for the whole quantity, charges both ways. Only from a packet as fresh as the page asks of every figure\n"
  "    // of the observer; the card prints it in the place of \"No money in a trade\".\n"
  "    else if(!p){\n"
  "      const pk=frame?.pack, c=pk && Number.isFinite(pk.at) && pk.at<=at && at-pk.at<=LEND_S ? pk.analysis?.rows?.find?.(x=>x?.k===a.strike+'|'+a.side) : null;\n"
  "      m.cost=c && Number.isFinite(c.netRs) && c.netRs<0 && c.q>0 ? {inOut:Math.round(-c.netRs*100)/100,units:c.q} : null;\n"
  "    }\n", 1),
 ("      cost:has&&p&&m.cost?m.cost:null,", "      cost:has&&m.cost&&(p?m.cost.rs!=null:m.cost.inOut!=null&&state1==='live')?m.cost:null,", 1),
 ("    const said1=(k,none)=>({line:has&&old<=OLD_S&&m.lines[k]&&age(m.lines[k].at)<=OLD_S?m.lines[k].v:none});\n",
  "    // K2-8: the words stand for a minute after their last reading, so they carry their own age (the total beside them may be fresh).\n"
  "    const said1=(k,none)=>{const on=has&&old<=OLD_S&&m.lines[k]&&age(m.lines[k].at)<=OLD_S, a=on?age(m.lines[k].at):null;\n"
  "      return {line:on?m.lines[k].v:none,ageMs:a==null?null:Math.round(1000*a)};};\n", 1),
])
print('m7 ok')
