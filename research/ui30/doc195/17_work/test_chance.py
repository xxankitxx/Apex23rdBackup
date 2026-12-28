"""py -3.13 test_chance.py   (also runs under pytest)"""
import importlib.util,json,os
H=os.path.dirname(os.path.abspath(__file__)); at=lambda *p: os.path.join(H,*p)
def load(path):
    s=importlib.util.spec_from_file_location("m"+str(abs(hash(path))),path); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
C=load(at("chance_reached.py")); CASES=json.load(open(at("cases.json"))); CALL={"chance":C.chance_reached,"move":C.average_minute_move,"usual":C.usual_option_move}
def test_shared_cases():
    assert len(CASES)==25
    for c in CASES:
        got=CALL[c["call"]](*c["args"]); assert (got is None)==(c["want"] is None) and (got is None or abs(got-c["want"])<1e-9),(c["what"],got,c["want"])
def test_shape():
    last=101
    for d in range(0,80):                                  # farther is never likelier
        x=C.chance_reached(d,4.8,10,4.8); assert 0<x<=last; last=x
    f=lambda mv,mins,us=4.8: C.chance_reached(14,mv,mins,us)
    assert f(4.8,5)<f(4.8,10)<f(4.8,20) and f(2,10)<f(4.8,10)<f(9,10) and f(4.8,10,3)<f(4.8,10,6)      # more time, a faster half-hour, a livelier month
    for bad in (float("nan"),float("inf"),"14",None,True):
        assert C.chance_reached(bad,4.8,10,4.8) is None and C.chance_reached(14,4.8,10,bad) is None and C.usual_option_move(7.2,bad if bad is not True else None) is None
    assert C.chance_reached(14,4.8,10) is None             # the usual movement is never assumed
def test_same_as_the_judged_version():
    F=load(at("frozen","chance_reached.py")); R=json.load(open(at("random_inputs.json"))); assert len(R)==2000 and all(F.chance_reached(*x)==C.chance_reached(*x) for x in R)
if __name__=="__main__":
    test_shared_cases(); test_shape(); test_same_as_the_judged_version(); R=json.load(open(at("random_inputs.json"))); json.dump([C.chance_reached(*x) for x in R],open(at("random_py.json"),"w")); print("python: 25 shared cases and the shape checks pass; 2,000 random answers equal the version judged on December")
