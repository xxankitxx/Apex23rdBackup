# Patch A. Runs the project's own tests of this file plus the new cases, on the copy named in APEX_COPY (before | after).
#   cd research/ui30/doc195/09_work ; APEX_COPY=after py -3.13 -B -m pytest -q -p no:cacheprovider test_a_mid_step.py
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import importlib.util,pathlib,sys
import pytest
HERE=pathlib.Path(__file__).parent; ROOT=HERE.parents[3]; sys.path.insert(0,str(ROOT))
import apex.engine                                                                      # the package only: no engine is started
spec=importlib.util.spec_from_file_location('apex.engine.dashboard_evidence',HERE/os.environ.get('APEX_COPY','after')/'dashboard_evidence.py')
mod=importlib.util.module_from_spec(spec); sys.modules[spec.name]=mod; spec.loader.exec_module(mod)
exec(compile((ROOT/'tests/test_dashboard_evidence.py').read_text(encoding='utf-8'),'tests/test_dashboard_evidence.py','exec'))
def test_runs_on_the_copy(): assert attach_quotes is mod.attach_quotes and '09_work' in mod.__file__
@pytest.mark.parametrize('late_ms',[.05,.26,1.66,50.])
def test_quote_that_lands_mid_step_is_new_not_missing(late_ms):
    state,snap=fixture(); snap['recv_ns'][0]=NOW*10**9+int(late_ms*1e6); snap['recv_ns'][2]=NOW*10**9+int(late_ms*1e6)
    attach_quotes(state,snap,NOW,0,-late_ms/1000,None)
    assert state['fut_age']==0 and state['heroes'][0]['age_s']==0
@pytest.mark.parametrize('ahead',[.26,1.,60.])
def test_a_stamp_well_ahead_of_the_clock_stays_unknown(ahead):
    state,snap=fixture(); snap['recv_ns'][2]=NOW*10**9+int(ahead*1e9)
    attach_quotes(state,snap,NOW,0,-ahead,None)
    assert state['fut_age'] is None and state['heroes'][0]['age_s'] is None
