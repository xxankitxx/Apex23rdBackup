"""Emit a synthetic dashboard fixture using a private simulated engine only."""
from pathlib import Path
import tempfile,sys,os,json
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
def main(out):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        for k in list(os.environ):
            if k.startswith("APEX_"):
                del os.environ[k]
        os.environ.update(APEX_DATA=folder,APEX_RESEARCH=folder,APEX_PORT="32674")
        import run_apex
        run_apex.live_policy_defaults(os.environ)
        from apex import config
        from tests import test_wp2
        os.environ["APEX_DATA"]=folder
        config.FILL_NEXT_PRINT=True
        from apex.engine import indpanel,learning,paper,summit
        assert Path(config.DATA_DIR)==Path(folder)
        # The panels have their own output root, separate from APEX_DATA.
        indpanel.LIVE_DIR=str(Path(folder)/"panels")
        Path(indpanel.LIVE_DIR).mkdir()
        state=learning.load_state()
        state["champion"]="conductor"
        learning.load_state=lambda:state
        test_wp2.EXP="2026-12-22"
        rig=test_wp2.Rig("odds152","2026-12-21")
        try:
            rig.warm(25240.)
            eng=rig.eng
            def dump(name):
                eng.publish()
                buf=eng.blob.read()[1]
                assert json.loads(buf).get("champion")=="conductor"
                (out/(name+".json")).write_bytes(buf)
            dump("flat")
            src=eng.books[summit.BRK]
            key="NIFTY|OPT|2026-12-22|25200|CE"
            if "--with-history" in sys.argv:
                from tests.test_summit_live_21dec import setup_history
                setup_history(eng.ctx,key,"keep")
            paper.request_entry(src,eng.ctx,eng.ctx["by_key"][key],"NOISE brk")
            eng._conductor_step(eng.ctx)
            for k in config.SUMMIT_LIVE_BOOKS[1:]:
                eng.shadow_conductors[k].step(eng.books[k],eng.books,eng.ctx)
            rig.step(25241.,30)
            p=eng.books["conductor"].pos
            assert p
            dump("entry")
            rig.step(25246.,4)
            # Advance displayed holding age for the UI fixture only, after all order processing.
            assert p is eng.books["conductor"].pos
            p["t_in"]-=180
            dump("held")
            eng.ctx["by_key"][key]["age"]=7.
            dump("stale")
            assert json.loads((out/"stale.json").read_bytes())["pos"]["win_chance"]["p"] is None
            print("Synthetic state written to",out)
        finally:
            for obj in ("ideas","watch","ledger","missed"):
                instance=getattr(rig.eng,obj,None)
                if instance and hasattr(instance,"close"):
                    instance.close()
            rig.close()
if __name__=="__main__":
    main(Path(sys.argv[1]).resolve())
