"""Doc 195, agent 21: on the option's last day the decay sentence tells that day's own decay, not a whole night's worth of it.

MEASURED holds what options really lost while Nifty stood within 5 points for 5 to 20 minutes on the recorded expiry days, in
rupees a unit a minute (middle, and the range that resampling whole days leaves), next to the figure the engine published."""
import pytest

from apex.engine import cmt_pair

T = {t.key: t for t in cmt_pair.TEMPLATES}["pair.decay"]
MEASURED = {"October and November": (-0.535, 0.080, 0.114, 0.157), "December": (-0.406, 0.106, 0.127, 0.144)}


def rupees(f):
    return float(T.slots(f)["decay"].replace("₹", "").replace(",", ""))


@pytest.mark.parametrize("when", list(MEASURED))
def test_the_expiry_day_sentence_is_near_what_was_really_lost(when):
    published, low, middle, high = MEASURED[when]
    f = dict(theta_rs_min=published * 1105, zero_dte=True)
    assert T.when(f)
    assert abs(rupees(f) - middle * 1105) <= 0.25 * middle * 1105, (rupees(f), middle * 1105)     # the old sentence is 3 to 5 times it
    assert 0.98 * low * 1105 <= rupees(f) <= 1.02 * high * 1105


def test_an_ordinary_day_says_what_it_always_said():
    for f in (dict(theta_rs_min=-141.6), dict(theta_rs_min=-141.6, zero_dte=False), dict(theta_rs_min=-141.6, zero_dte=None)):
        assert T.when(f) and rupees(f) == 142
    assert T.pick(1, 0).format(**T.slots(dict(theta_rs_min=-141.6))) == "If Nifty stands still, this trade loses about ₹142 a minute to time."


def test_no_figure_no_sentence():
    for f in ({}, dict(theta_rs_min=None), dict(theta_rs_min=0.0, zero_dte=True), dict(theta_rs_min=None, zero_dte=True)):
        assert not T.when(f)
