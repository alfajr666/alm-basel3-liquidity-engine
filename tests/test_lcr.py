import pytest

from alm_liquidity import lcr as L


def test_weighted_line_golden():
    line = L.FlowLine("x", "x", "retail_stable", 200.0, 0.05)
    assert line.weighted_idr_bn == pytest.approx(10.0)


def test_total_weighted_sum():
    lines = [L.FlowLine("a", "a", "c", 100, 0.1), L.FlowLine("b", "b", "c", 50, 1.0)]
    assert L.total_weighted(lines) == pytest.approx(60.0)


def test_inflow_cap_binds():
    assert L.cap_inflows(90.0, 100.0) == pytest.approx(75.0)
    res = L.compute_lcr_from_totals(150.0, 100.0, 90.0)
    assert res.inflows_capped == pytest.approx(75.0)
    assert res.net_outflows == pytest.approx(25.0)
    assert res.lcr == pytest.approx(6.0)
    assert res.inflow_cap_binding


def test_inflow_cap_not_binding():
    res = L.compute_lcr_from_totals(150.0, 100.0, 50.0)
    assert res.net_outflows == pytest.approx(50.0)
    assert res.lcr == pytest.approx(3.0)
    assert not res.inflow_cap_binding


def test_net_outflow_is_at_least_25pct_of_outflows():
    for inflows in (0.0, 10.0, 75.0, 500.0):
        res = L.compute_lcr_from_totals(100.0, 200.0, inflows)
        assert res.net_outflows >= 0.25 * 200.0 - 1e-9


def test_negative_flows_rejected():
    with pytest.raises(ValueError):
        L.cap_inflows(-1.0, 10.0)


def test_statutory_rates_from_pojk_text():
    assert L.statutory_range("retail_stable", "outflow") == (0.05, 0.05)
    assert L.statutory_range("retail_less_stable", "outflow") == (0.10, 0.10)
    assert L.statutory_range("derivatives", "outflow") == (1.00, 1.00)
    assert L.statutory_range("corp_operational", "outflow") == (0.05, 0.25)


def test_higher_runoff_lowers_lcr():
    base = L.compute_lcr_from_totals(100.0, 80.0, 20.0).lcr
    worse = L.compute_lcr_from_totals(100.0, 90.0, 20.0).lcr
    assert worse < base


def test_envelope_orders_and_contains_point_estimate():
    out = {"retail_stable": 100.0, "corp_operational": 100.0}
    inf = {"performing": 50.0}
    lowest, highest = L.lcr_envelope(100.0, out, inf)
    point = L.compute_lcr_from_totals(100.0, 100 * 0.05 + 100 * 0.15, 50 * 0.75).lcr
    assert lowest < point < highest


def test_implied_rate():
    assert L.implied_rate(200.0, 50.0) == pytest.approx(0.25)
    assert L.implied_rate(0.0, 0.0) is None
