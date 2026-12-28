"""Bounded consumer of each completed quote scan. No schedules or permanent service."""
from ledger import *
import psutil,time,traceback
if __name__=='__main__':
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    end=read(B/'campaign.json')['deadline']
    days=[d for d,v in read(B/'inventory.json').items()if v['eligible']]
    dst=B/'ledger';dst.mkdir(exist_ok=True)
    def progress(label,n):
        if os.getenv('CODEX_ACTIVITY_FILE'):
            atomic(Path(os.environ['CODEX_ACTIVITY_FILE']),dict(stage=label,completed=n,total=len(days)))
    while time.time()<end and not (B/'stop').exists():
        missing=[d for d in days if not (dst/(d+'.json')).exists()]
        if not missing:break
        todo=[d for d in missing if (F/(d+'.json')).exists()]
        if not todo:
            progress('Awaiting next independent packet check',len(days)-len(missing));time.sleep(30);continue
        for d in todo:
            progress(d+' · 13 admission or exit policies, 2 cost assumptions',len(days)-len(missing))
            try:summarize(d,dst)
            except Exception:
                (dst/(d+'.error')).write_text(traceback.format_exc(),'utf8')
                raise
    done=len(list(dst.glob('????-??-??.json')))
    progress('Order-path evaluation complete for available dates',done)
    print('Processed',done,'dates')
