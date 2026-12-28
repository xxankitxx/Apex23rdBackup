"""All proven faults in one file for the menders: the testers' (journal of round 1) and the list sceptic's holes.
py -3.13 research/ui30/break/collect.py  ->  research/ui30/break/faults_all.json and a count by group."""
import json, os, sys, glob
sys.stdout.reconfigure(encoding='utf-8')
W = os.path.expanduser('~/.claude/projects/D--ApexOptions/3e124cce-665e-412d-8370-30a069700fd8/subagents/workflows')
out = {'faults': [], 'held': {}, 'notChecked': {}, 'forOwner': {}, 'holes': [], 'no_answer_yet': []}
lab = {}
for run in ('wf_559ce06a-9f1', 'wf_c3a2759b-76d'):      # round 1 (Opus) and the last tester K4, started anew on Fable at 20:17
    f = W + '/' + run + '/journal.jsonl'
    if not os.path.exists(f): continue
    for l in open(f, encoding='utf-8'):
        j = json.loads(l)
        if j['type'] == 'started': lab[j['key']] = j['label'].split()[0]
        elif j['type'] == 'result' and isinstance(j.get('result'), dict):
            k = lab[j['key']]; r = j['result']
            if run == 'wf_559ce06a-9f1' and k == 'K4': continue      # told to stand down
            out['faults'] += r.get('faults', []); out['held'][k] = r.get('held', []); out['notChecked'][k] = r.get('notChecked', []); out['forOwner'][k] = r.get('forOwner', [])
out['no_answer_yet'] = [k for k in ('K1', 'K2', 'K3', 'K4', 'K5', 'K6') if k not in out['held']]
lab = {}
for l in open(W + '/wf_a57e8ade-326/journal.jsonl', encoding='utf-8'):
    j = json.loads(l)
    if j['type'] == 'started': lab[j['key']] = j['label']
    elif j['type'] == 'result' and isinstance(j.get('result'), dict) and 'sceptic' in lab.get(j['key'], ''):
        out['holes'] += [{'from': lab[j['key']], 'text': x} for x in j['result'].get('problems', [])]
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'faults_all.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
from collections import Counter
print(len(out['faults']), 'faults', dict(Counter(f['group'] + ' ' + f['grade'] for f in out['faults'])), '| holes', len(out['holes']), '| no answer yet', out['no_answer_yet'])
