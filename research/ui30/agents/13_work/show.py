import json,sys
sys.stdout.reconfigure(encoding='utf8')
d=json.load(open('D:/ApexOptions/research/ui30/agents/13_work/texts.json',encoding='utf8'))
for k,v in d.items():
    print('##',k,'| stale:',v['stale'],'| tag',v['tag']);print('  POS',v['pos'][:2300])
    if k in('pre','held','flat','held_mark','flat_frozen','flat_paused','flat_battery','closed','held_login','held_nofee'): print('  HEAD',v['head'].split('| Position |')[0][:900])
    if k in('pre','flat','held'): print('  ACC',v['acc'][:1800])
    if k in('pre','flat','held','near','held_nofee'): print('  H',v['h'])
