"""Nightly: count the checked record shown with each trade (apex/engine/track.py, docs/123) from the live paper files.

    py -3.13 research/conductor/prob_record.py [day]        (the day argument is accepted and not needed)"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from apex.engine import track                                              # noqa: E402

if __name__ == "__main__":
    r = track.build()
    print(f"{track.PATH}: {len(r['days'])} days, {len(r['books'])} books")
