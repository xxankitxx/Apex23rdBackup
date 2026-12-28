"""Row 151, second half: view().cost names the basis of the price paid. py -3.13 m5_basis.py ROOT
The card could only say "estimate" or "order book" (est). Now cost.basis is the engine's own word for the purchase:
'sweep' (the order book's offers for the whole quantity), 'touch' (the best offer), 'ltp' (the rule's price, no quote),
or null when the trade does not say. est is unchanged. The card's tooltip is live-card.js: see for_card.py."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
S = sys.argv[1].rstrip('/') + '/apex/static/'
sub(S + 'insights.js', [
 ("even:r.basisKind==='account'&&r.even>0?r.even:null,est:r.fillIn!=='sweep'};   // even: the sale price that gives the money back; est: bought at the best offer, not at a walk through the visible ones\n",
  "even:r.basisKind==='account'&&r.even>0?r.even:null,est:r.fillIn!=='sweep',\n"
  "        basis:['sweep','touch','ltp'].includes(r.fillIn)?r.fillIn:null};   // even: the sale price that gives the money back; est: bought at the best offer, not at a walk through the visible ones;\n"
  "        // basis (row 151): which price PAID is. sweep: the order book's offers for the whole quantity; touch: the best offer; ltp: the rule's price, no quote; null: not said\n", 1),
])
print('m5 ok')
