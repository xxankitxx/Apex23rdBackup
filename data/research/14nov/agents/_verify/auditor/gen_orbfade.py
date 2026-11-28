"""verifier wrapper: the auditor's orbfade, loaded by path from agents/auditor/gens.py (unchanged)."""
import importlib.util
_p = r"D:\ApexOptions\data\research\14nov\agents\auditor\gens.py"
_s = importlib.util.spec_from_file_location("auditor_gens_v", _p)
_m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
signals = _m.orbfade
