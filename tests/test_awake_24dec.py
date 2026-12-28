"""23 Dec: the laptop idled into standby during market hours in November (docs/187 G)."""
from apex import awake


def test_hold_asks_for_system_and_display_and_release_clears_only_that():
    seen = []
    api = lambda f: seen.append(f) or 1
    assert awake.hold(api) and awake.release(api)
    assert seen == [0x80000003, 0x80000000]


def test_a_refusal_or_an_error_is_only_false():
    def boom(_):
        raise OSError
    assert awake.hold(lambda f: 0) is False and awake.hold(boom) is False and awake.release(boom) is False
