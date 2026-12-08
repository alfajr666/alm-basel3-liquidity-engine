import pytest

from alm_liquidity import calibration as cal
from alm_liquidity import data as data_mod


def test_lcr_reproduces_disclosed_ratio(dataset):
    c = cal.calibrate_lcr(dataset)
    assert abs(c["difference_pp"]) < 0.01
    assert c["result"].net_outflows == pytest.approx(
        dataset.lcr.disclosed_net_outflows_idr_bn, abs=0.01
    )
    assert c["result"].outflows == pytest.approx(
        dataset.lcr.disclosed_outflows_weighted_idr_bn, abs=0.01
    )


def test_every_implied_rate_lies_inside_the_statutory_range(dataset):
    for r in cal.classify_rates(dataset):
        assert r["inside_statutory_range"], r["code"]


def test_single_rate_lines_equal_the_pojk_rate(dataset):
    single = [
        r
        for r in cal.classify_rates(dataset)
        if r["kind"] == "outflow" and r["single_statutory_rate"]
    ]
    assert len(single) >= 5
    for r in single:
        assert r["implied_rate_dec"] == pytest.approx(r["statutory_min"], abs=1e-4), r["code"]


def test_disclosed_lcr_inside_envelope(dataset):
    c = cal.calibrate_lcr(dataset)
    assert c["envelope_lowest"] < dataset.lcr.disclosed_lcr_dec < c["envelope_highest"]


def test_nsfr_reproduces_disclosed_ratio(dataset):
    c = cal.calibrate_nsfr(dataset)
    assert abs(c["difference_pp"]) < 0.01
    assert c["result"].asf == pytest.approx(dataset.nsfr.disclosed_asf_idr_bn, abs=0.01)
    assert c["result"].rsf == pytest.approx(dataset.nsfr.disclosed_rsf_idr_bn, abs=0.01)


def test_nsfr_factor_rows_match_disclosed_weighted_values(dataset):
    gaps = {r["category"]: r["gap_idr_bn"] for r in cal.nsfr_row_reconciliation(dataset)}
    for cat, gap in gaps.items():
        if cat != "corp_nonfi_other":
            assert abs(gap) < 0.01, cat
    # the one row the template cannot decompose (FI/central-bank funding hidden in 'other')
    assert gaps["corp_nonfi_other"] == pytest.approx(70.558244e3, rel=1e-6)


def test_naive_nsfr_without_back_solve_overstates(dataset):
    naive = cal.calibrate_nsfr(dataset, back_solve=False)
    assert naive["difference_pp"] > 1.0


def test_back_solved_split_is_inside_bounds(dataset):
    x = dataset.nsfr.derived_fi_cb_funding_lt_6m_idr_bn
    corp = next(r for r in dataset.nsfr.asf_rows if r.category == "corp_nonfi_other")
    assert 0 < x < 487.740058e3
    assert corp.buckets_idr_bn["lt_6m"] + x == pytest.approx(487.740058e3, rel=1e-9)


def test_derive_fi_funding_rejects_inconsistent_row():
    with pytest.raises(ValueError):
        data_mod.derive_fi_cb_funding_lt6m([0, 100, 0, 0, 1000])


def test_rebuilt_share_of_rsf_is_majority(dataset):
    assert cal.calibrate_nsfr(dataset)["rsf_rebuilt_share"] > 0.85


def test_level2b_residual_sensitivity_triggers_the_15pct_cap(dataset):
    base = cal.hqla_base_stock(dataset)
    l2b = cal.hqla_residual_sensitivity(dataset, "L2B")
    l2a = cal.hqla_residual_sensitivity(dataset, "L2A")
    assert base.adjustment_15pct_cap == 0.0
    assert l2b.adjustment_15pct_cap > 0.0
    assert l2b.total_post_cap < base.total_post_cap
    assert l2a.total_post_cap <= base.total_post_cap
    assert l2b.level2b_post_cap / l2b.total_post_cap == pytest.approx(0.15)


def test_balance_sheet_totals_consistent(dataset):
    assert dataset.balance_sheet.deposits_total_idr_bn < dataset.balance_sheet.total_assets_idr_bn
    assert dataset.lcr.hqla_total_idr_bn < dataset.balance_sheet.total_assets_idr_bn
