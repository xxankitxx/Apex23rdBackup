"""ts_c20_9y (16 Nov 2026, docs/65): c20_9y with BOTH of its tested exit changes.

    expiry days   the premium take-profit at +60 % of tp_c20_9y (c20_9y_tp60.py, 13 Nov)
    normal days   the 15-minute stall exit of st15_c20_9y (c20_9y_st15.py, 14 Nov): a trade that has never been 8 % up
                  and sits within 4 % of its entry after 15 minutes is sold

Each change acts on its own kind of day and on nothing else, so this book's trades are tp_c20_9y's on expiry days and
st15_c20_9y's on every other day; entries are c20_9y's own. On the 13 sessions of the 16 Nov investigation, leading the
live account alone: +1,180 % against +1,000 % for c20_9y and +936 % for the five-book pool; 38 losing trades of 89
against 41 of 88; on 16 Nov the day's one trade ends -3.4 % instead of -14.9 %.
"""
from . import c20_9y_st15 as _st
from . import c20_9y_tp60 as _tp


class Strategy(_st._StallMixin, _tp.Strategy):
    pass
