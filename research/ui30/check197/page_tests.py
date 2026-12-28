from pathlib import Path
import json,os,subprocess,re,sys
out=Path(__file__).resolve().parent/'results'
name=sys.argv[1]
cases=[['tests/'+f+'.cjs'] for f in ['dashboard_169','ideas184_accounts','giveback_195','ideas184_model','ideas186_accounts','mend_page2_25dec','page188_cost','ui188_glance']]
cases+=[['tests/js/lab_payload_contract_test.js'],['tests/js/forecast_headline_test.js','apex/static/app.js'],['tests/js/voice_card_test.js','apex/static/voice.js','tests/fixtures/voice']]
if name=='full':
    cases=[[str(p)] for p in sorted(Path('tests').glob('*.cjs')) if p.name!='live187_flicker_measure.cjs']+cases[-3:]
errors=0
with (out/(name+'.txt')).open('w',encoding='utf8') as log:
    for i,args in enumerate(cases,1):
        p=subprocess.run(['node',*args],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf8',errors='replace',timeout=600)
        if p.returncode:
            errors+=1
            (out/'fails'/(Path(args[0]).stem+'.txt')).write_text(p.stdout,encoding='utf8')
        print('FAIL' if p.returncode else 'ok',args[0],(p.stdout.strip().splitlines() or [''])[-1][:130],file=log,flush=True)
        if f:=os.getenv('CODEX_ACTIVITY_FILE'):
            temp=Path(f+'.tmp')
            temp.write_text(json.dumps(dict(stage='Page files checked',completed=i,total=len(cases))),'utf8')
            temp.replace(f)
print(len(cases),'files,',errors,'failures')
sys.exit(bool(errors))