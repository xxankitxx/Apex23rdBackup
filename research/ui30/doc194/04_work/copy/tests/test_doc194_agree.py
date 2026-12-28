"""docs/194: agree.json must be written again when a listed book SELLS, or the screen goes on calling it a holder.
APEX_AGREE=<file> tests another copy of the module."""
import importlib.util, os, types
spec = importlib.util.spec_from_file_location("apex.engine.agree_t", os.environ.get("APEX_AGREE") or
                                              os.path.join(os.path.dirname(__file__), "..", "apex", "engine", "agree.py"))
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)


def test_a_sale_is_written():
    P = lambda t: dict(rr="CE", strike=25000, key="k", t_in=t, time_in="10:00:00", entry=100.0)
    B = lambda pos, tr=(): types.SimpleNamespace(pos=pos, trades=list(tr))
    books = {"conductor": B(dict(P(1000.0), src="apex_edge")), "apex_edge": B(P(1000.0)), "m2.0_s0.5": B(P(1000.0))}
    lv = A.Live("2026-12-24", None, ("apex_edge", "spot_orb45"))
    assert lv.step(books, "conductor", 1010.0, "10:00:10")["agree"][0]["held"] is True
    assert lv.step(books, "conductor", 1012.0, "10:00:12") is None
    books["m2.0_s0.5"] = B(None, [dict(P(1000.0), t_out=1013.0, time_out="10:00:13", ret_pct=1.0)])
    v = lv.step(books, "conductor", 1014.0, "10:00:14")
    assert v is not None and v["agree"][0]["held"] is False
