import pytest

from research.conductor.quote_comparison import reprice, book_comparison


def book(**changes):
    trade = dict(entry_ask=100., entry_bid=99., exit_bid=110., exit_ask=111.,
                 exit=110., t_in=1., t_out=2., exit_quote_age=.5)
    trade.update(changes)
    return {'trades': [trade]}


def test_whole_lots_and_cost_sensitivity():
    assert reprice(book())['return_pct'] == 9.75
    assert reprice(book(), .005)['return_pct'] == 9.2625


@pytest.mark.parametrize('change', [dict(entry_ask=None), dict(exit_bid=float('nan')),
                                  dict(exit_quote_age=6), dict(entry_bid=101),
                                  dict(t_out=0), dict(adjustment=True)])
def test_invalid_records_are_not_silently_repriced(change):
    assert reprice(book(**change))['return_pct'] is None


def test_no_zero_filling_missing_book_days():
    out = book_comparison({'d1': {'conductor':book(), 'new':book()}, 'd2':{'conductor':book()}})
    assert out['books']['new']['common_days'] == 1
    assert out['books']['conductor']['common_days'] == 2


def test_missing_quote_age_is_disclosed():
    result = reprice(book(exit_quote_age=None))
    assert result['missing_exit_quote_ages'] == 1
    assert result['entry_quote_age_verified'] is False


def test_overlap_and_open_position_are_not_reported_as_complete():
    b = book()
    b['trades'] *= 2
    assert reprice(b)['return_pct'] is None
    assert reprice(dict(book(), pos={'entry':100}))['return_pct'] is None
