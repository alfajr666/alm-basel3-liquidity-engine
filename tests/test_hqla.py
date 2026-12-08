import numpy as np
import pytest

from alm_liquidity import hqla as hq


def test_haircuts_golden():
    assert hq.apply_haircut(100.0, "L1") == 100.0
    assert hq.apply_haircut(100.0, "L2A") == pytest.approx(85.0)
    assert hq.apply_haircut(100.0, "L2B_RMBS") == pytest.approx(75.0)
    assert hq.apply_haircut(100.0, "L2B_OTHER") == pytest.approx(50.0)


def test_no_cap_binding():
    s = hq.hqla_stock(80.0, 10.0, 5.0)
    assert s.adjustment_15pct_cap == 0.0 and s.adjustment_40pct_cap == 0.0
    assert s.total_post_cap == pytest.approx(95.0)


def test_level2b_exceeds_15pct_cap():
    # L1 85, L2B 30: 15/85*85 = 15 and 15/60*85 = 21.25 -> adjustment = max(15, 8.75) = 15.
    s = hq.hqla_stock(85.0, 0.0, 30.0)
    assert s.adjustment_15pct_cap == pytest.approx(15.0)
    assert s.adjustment_40pct_cap == pytest.approx(0.0)
    assert s.total_post_cap == pytest.approx(100.0)
    assert s.level2b_post_cap / s.total_post_cap == pytest.approx(0.15)


def test_level2_exceeds_40pct_cap_only():
    s = hq.hqla_stock(60.0, 60.0, 0.0)
    assert s.adjustment_15pct_cap == 0.0
    assert s.adjustment_40pct_cap == pytest.approx(20.0)
    assert s.total_post_cap == pytest.approx(100.0)
    assert s.level2_post_cap / s.total_post_cap == pytest.approx(0.40)


def test_both_caps_bind_hand_computed():
    # L1 50, L2A 40, L2B 30. adj15 = max(30-15/85*90, 30-0.25*50) = 17.5
    # adj40 = 40+30-17.5-(2/3)*50 = 19.1667; total = 120-17.5-19.1667 = 83.3333
    s = hq.hqla_stock(50.0, 40.0, 30.0)
    assert s.adjustment_15pct_cap == pytest.approx(17.5)
    assert s.adjustment_40pct_cap == pytest.approx(19.0 + 1 / 6)
    assert s.total_post_cap == pytest.approx(250.0 / 3.0)
    assert s.level2_post_cap / s.total_post_cap == pytest.approx(0.40)
    assert s.level2b_post_cap / s.total_post_cap == pytest.approx(0.15)


def test_level1_only_has_no_adjustment():
    s = hq.hqla_stock(123.0, 0.0, 0.0)
    assert s.total_post_cap == 123.0


def test_caps_hold_for_random_portfolios():
    rng = np.random.default_rng(20261130)
    for _ in range(500):
        l1, l2a, l2b = rng.uniform(0, 100, 3)
        s = hq.hqla_stock(l1, l2a, l2b)
        assert s.total_post_cap <= l1 + l2a + l2b + 1e-9
        assert s.total_post_cap >= l1 - 1e-9
        assert s.level2_post_cap <= 0.40 * s.total_post_cap + 1e-9
        assert s.level2b_post_cap <= 0.15 * s.total_post_cap + 1e-9


def test_unwind_of_secured_funding_relaxes_the_cap():
    # Pledged L1 collateral (20) returns when secured funding maturing inside 30 days unwinds,
    # so the adjusted L1 is 80 and the 40% cap removes less.
    without = hq.hqla_stock(60.0, 60.0, 0.0)
    with_unwind = hq.hqla_stock(60.0, 60.0, 0.0, unwind_l1=20.0)
    assert without.adjustment_40pct_cap == pytest.approx(20.0)
    assert with_unwind.adjustment_40pct_cap == pytest.approx(60.0 - (2.0 / 3.0) * 80.0)
    assert with_unwind.total_post_cap > without.total_post_cap


def test_negative_adjusted_amount_rejected():
    with pytest.raises(ValueError):
        hq.cap_adjustments(10.0, -1.0, 0.0)


def test_classification():
    assert hq.classify_asset("bi_placement") == "L1"
    assert hq.classify_asset("corp_aa_minus") == "L2A"
    assert hq.classify_asset("rmbs_aa") == "L2B_RMBS"
    with pytest.raises(ValueError):
        hq.classify_asset("junk_bond")


def test_stock_from_market_values_golden():
    # L1 100, L2A 100 -> 85, L2B other 100 -> 50: adj15 = 25, adj40 = 43.333, total = 166.667
    s = hq.build_stock_from_market_values({"L1": 100.0, "L2A": 100.0, "L2B_OTHER": 100.0})
    assert s.level2a == pytest.approx(85.0) and s.level2b == pytest.approx(50.0)
    assert s.adjustment_15pct_cap == pytest.approx(25.0)
    assert s.total_post_cap == pytest.approx(500.0 / 3.0)
