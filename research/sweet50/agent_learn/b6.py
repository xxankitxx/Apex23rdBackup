from b5 import *
M=[V(PeakStop,"Peak_q35",qq=.35),V(PeakStop,"Peak_q65",qq=.65),V(PeakStop,"Peak_f15",fl=15),V(PeakStop,"Peak_f3",fl=3),V(Elo,"Elo12",top=12),V(Elo,"Elo40",top=40),V(BadCrowd,"Bad2",mg=2),V(BadCrowd,"Bad0",mg=0),V(BadCrowd,"Bad7",mg=7),V(BadCrowd,"Bad_l",bl=-.6),V(BigLoss,"BL2",q=.2),V(BigLoss,"BL4",q=.4),V(Boost,"Bo2",q=.2),V(Boost,"Bo4",q=.4)]
MECHS=[dict(name=c.__name__,how="",make=c) for c in M]
