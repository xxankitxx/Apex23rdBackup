"""Stable detached Forecast Lab reads, including attach and close. Private mapping only."""
import importlib.util
import json
from multiprocessing.shared_memory import SharedMemory
from pathlib import Path
from statistics import median
import sys
import time
from uuid import uuid4
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from apex.forecast_lab import live


def measure(prior):
    test_name="lab243_"+uuid4().hex
    assert test_name!=live.config.SHM_TABLE
    owner=SharedMemory(name=test_name,create=True,size=live.TABLE_BYTES)
    try:
        ctrl=np.zeros(1,dtype=live.CTRL_DTYPE)
        ctrl["magic"]=live.MAGIC
        owner.buf[:ctrl.nbytes]=ctrl.tobytes()
        rows=np.zeros(live.config.MAX_ROWS,dtype=live.ROW_DTYPE)
        rows['seq']=np.arange(len(rows))*2
        rows['recv_ns']=10**12
        rows['ltp']=np.arange(len(rows))+48.25
        rows['ttq']=1000
        rows['bq']=np.arange(5)+12
        rows['aq']=np.arange(5)+5
        expected=rows.tobytes()
        owner.buf[live.CTRL_BYTES:live.TABLE_BYTES]=expected
        outputs={'before':[],'after':[]}
        for i in range(400):
            for k in (('before','after') if i%2 else ('after','before')):
                f=prior if k=='before' else live
                start=time.perf_counter_ns()
                result,why=f.read_table(test_name)
                elapsed=time.perf_counter_ns()-start
                assert why is None and result[1].tobytes()==expected
                outputs[k].append(elapsed)
        assert bytes(owner.buf[live.CTRL_BYTES:live.TABLE_BYTES])==expected
        return outputs
    finally:
        owner.close()
        owner.unlink()


if __name__=='__main__':
    if not __debug__:raise SystemExit("Enable assertions")
    spec=importlib.util.spec_from_file_location("apex.forecast_lab.prior",sys.argv[1])
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    outputs=measure(mod)
    Path(sys.argv[2]).write_text(json.dumps(outputs)+'\n',encoding='utf8')
    for k,a in outputs.items():
        print(k,len(a),median(a)/1e3,sorted(a)[379]/1e3,max(a)/1e3,"us")
