"""Flat Summit prose should never invent a peer vote."""
import pytest

from apex.engine.decision_commentary import summit_commentary


def words(peer):
    out = {"mode": "WAITING"}
    summit_commentary(out, None, {"summit_peers": peer}, None)
    return out["commentary"]


@pytest.mark.parametrize("bad", [True, False, float("inf"), float("nan"), "0.8", None])
def test_invalid_peer_cannot_confirm(bad):
    for pair in ({"bank": bad, "fin": bad}, {"coverage": bad, "basket": .001},
                 {"coverage": 1, "basket": bad}, bad):
        result = words(pair)
        assert "Fewer than two" in result and "One-minute moves" not in result


@pytest.mark.parametrize("coverage,ok", [(0.69, False), (.70, True), (1., True), (1.1, False)])
def test_peer_coverage_boundaries(coverage, ok):
    result = words({"bank": .003, "basket": -.001, "coverage": coverage})
    assert "Bank Nifty +0.30%" in result
    assert ("heavyweights -0.10%" in result) is ok
    assert ("Fewer than two" in result) is not ok
