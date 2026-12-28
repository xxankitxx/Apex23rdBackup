"""Agent 26: how often the page's count at 30 to 59 seconds would rest on a 30-second reading (none), and the pair's own record by its count."""
import json
j=json.load(open('D:/ApexOptions/apex/engine/summit_odds_pair.json')); print({k:v for k,v in j.items() if k not in('bands','books')}); print(j['books'])
for b in j['bands']: print(b)
