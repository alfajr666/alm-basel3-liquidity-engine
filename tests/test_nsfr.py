import pytest

from alm_liquidity import nsfr as N
from alm_liquidity import params


def test_weighted_amount_golden():
    # 100 no-maturity stable retail at 95% + 10 at >=1y at 100% = 105
    got = N.weighted_amount(
        {"no_maturity": 100.0, "ge_1y": 10.0}, params.ASF_FACTORS["retail_stable"]
    )
    assert got == pytest.approx(105.0)


def test_mortgage_rsf_golden():
    # RW<=35% mortgage: 100 at >=1y x 65% + 40 at 6m-1y x 50% = 85
    got = N.weighted_amount(
        {"ge_1y": 100.0, "6m_to_1y": 40.0}, params.RSF_FACTORS["mortgages_le35rw"]
    )
    assert got == pytest.approx(85.0)


def test_unknown_bucket_and_negative_rejected():
    with pytest.raises(ValueError):
        N.weighted_amount({"5y": 1.0}, params.ASF_FACTORS["capital"])
    with pytest.raises(ValueError):
        N.weighted_amount({"ge_1y": -1.0}, params.ASF_FACTORS["capital"])


def test_nsfr_ratio_and_passthrough():
    asf = N.compute_asf({"capital": {"ge_1y": 100.0}}, weighted_passthrough={"misc": 20.0})
    rsf = N.compute_rsf({"loans_nonfi_gt35rw": {"ge_1y": 100.0}})
    res = N.compute_nsfr(asf, rsf)
    assert res.asf == pytest.approx(120.0)
    assert res.rsf == pytest.approx(85.0)
    assert res.nsfr == pytest.approx(120.0 / 85.0)


def test_off_balance_sheet_charge():
    rsf = N.compute_rsf({}, off_balance_sheet_commitments=200.0)
    assert rsf["off_balance_sheet"] == pytest.approx(10.0)


def test_zero_rsf_rejected():
    with pytest.raises(ValueError):
        N.compute_nsfr({"a": 1.0}, {"b": 0.0})


def test_all_factors_in_unit_interval():
    for table in (params.ASF_FACTORS, params.RSF_FACTORS):
        for cat, row in table.items():
            assert set(row) == set(params.BUCKETS), cat
            assert all(0.0 <= f <= 1.0 for f in row.values()), cat


def test_factors_do_not_fall_with_longer_maturity():
    order = ["lt_6m", "6m_to_1y", "ge_1y"]
    for table in (params.ASF_FACTORS, params.RSF_FACTORS):
        for cat, row in table.items():
            vals = [row[b] for b in order]
            assert vals == sorted(vals), f"{cat}: {vals}"
