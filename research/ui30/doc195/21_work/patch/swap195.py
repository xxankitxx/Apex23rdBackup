"""pytest plugin: with SWAP195=new the project's modules named here are read from the patched copies. Nothing is written."""
import os, sys, importlib.util
H=os.path.dirname(os.path.abspath(__file__))
MAP={'apex.forecast_lab.core':H+'/new/forecast_core.py','apex.engine.cmt_pair':H+'/new/cmt_pair.py'}
class Finder:
    @staticmethod
    def find_spec(name,path=None,target=None):
        if os.environ.get('SWAP195')=='new' and name in MAP: return importlib.util.spec_from_file_location(name,MAP[name])
sys.meta_path.insert(0,Finder); sys.dont_write_bytecode=True
def pytest_report_header(config): return 'SWAP195='+os.environ.get('SWAP195','old')
