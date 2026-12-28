import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; data = HERE/"run"/"doc210"/"nat1"
for n in list(os.environ):
    if n.startswith("APEX_"): del os.environ[n]
os.environ.update(APEX_PORT="9497", APEX_DATA=str(data), APEX_RESEARCH=str(data/"research"), APEX_SUMMIT_LIVE="entry_plan_pressure")
sys.path.insert(0, "D:/ApexOptions"); os.chdir("D:/ApexOptions")
from apex.gateway import live_shadow_comparison as f
print("on :", f().body[:90]); os.environ["APEX_SHADOW24"] = "0"; print("off:", f().body)
