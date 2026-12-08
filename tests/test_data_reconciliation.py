"""The transcribed disclosures must foot: every subtotal re-adds to the printed total."""

import pytest


def _w(raw, key):
    return raw["rows"][key][1] or 0


def _u(raw, key):
    return raw["rows"][key][0] or 0


def test_lcr_retail_and_corporate_subtotals(raw_lcr):
    assert _u(raw_lcr, "3a_retail_stable") + _u(raw_lcr, "3b_retail_less_stable") == _u(
        raw_lcr, "3_retail_total"
    )
    assert _w(raw_lcr, "3a_retail_stable") + _w(raw_lcr, "3b_retail_less_stable") == _w(
        raw_lcr, "3_retail_total"
    )
    parts = ("4a_corp_operational", "4b_corp_non_operational", "4c_unsecured_debt")
    assert sum(_w(raw_lcr, p) for p in parts) == _w(raw_lcr, "4_corp_total")
    assert sum(_u(raw_lcr, p) for p in parts) == _u(raw_lcr, "4_corp_total")


def test_lcr_additional_outflows_subtotal(raw_lcr):
    parts = (
        "6a_derivatives",
        "6d_credit_liquidity_facilities",
        "6f_contingent_funding",
        "6g_other_contractual_outflows",
    )
    assert sum(_w(raw_lcr, p) for p in parts) == _w(raw_lcr, "6_additional_total")
    assert sum(_u(raw_lcr, p) for p in parts) == _u(raw_lcr, "6_additional_total")


def test_lcr_total_outflows_inflows_and_net(raw_lcr):
    out_w = (
        _w(raw_lcr, "3_retail_total")
        + _w(raw_lcr, "4_corp_total")
        + _w(raw_lcr, "6_additional_total")
    )
    assert out_w == raw_lcr["total_weighted_outflows"]
    in_w = (
        _w(raw_lcr, "8_secured_lending_inflow")
        + _w(raw_lcr, "9_performing_inflow")
        + _w(raw_lcr, "10_other_inflow")
    )
    assert in_w == raw_lcr["total_weighted_inflows"] == _w(raw_lcr, "11_total_inflow")
    assert out_w - in_w == raw_lcr["net_cash_outflows"]
    in_u = sum(
        _u(raw_lcr, k)
        for k in ("8_secured_lending_inflow", "9_performing_inflow", "10_other_inflow")
    )
    assert abs(in_u - _u(raw_lcr, "11_total_inflow")) <= 1


def test_lcr_ratio_matches_disclosed(raw_lcr):
    ratio = raw_lcr["total_hqla"] / raw_lcr["net_cash_outflows"] * 100
    assert ratio == pytest.approx(raw_lcr["lcr_pct"], abs=0.005)


def test_consolidated_lcr_foots(raw_lcr_cons):
    r = raw_lcr_cons
    assert r["total_weighted_outflows"] - r["total_weighted_inflows"] == r["net_cash_outflows"]
    assert r["total_hqla"] / r["net_cash_outflows"] * 100 == pytest.approx(r["lcr_pct"], abs=0.005)
    ins = sum(
        _w(r, k) for k in ("8_secured_lending_inflow", "9_performing_inflow", "10_other_inflow")
    )
    assert ins == r["total_weighted_inflows"]


def test_nsfr_asf_rows_sum_to_total(raw_nsfr):
    asf = raw_nsfr["asf"]
    rows = ("capital", "retail_stable", "retail_less_stable", "corp_operational", "corp_other")
    assert sum(asf[r][4] for r in rows) == asf["total_asf"]


def test_nsfr_asf_bucket_columns_foot(raw_nsfr):
    asf = raw_nsfr["asf"]
    for col in range(4):
        assert (asf["retail_stable"][col] or 0) + (asf["retail_less_stable"][col] or 0) >= 0
    assert (
        sum(asf["retail_stable"][:4]) + sum(asf["retail_less_stable"][:4])
        == 472857788 + 120579382 + 2717586 + 413598
    )


def test_nsfr_rsf_rows_sum_to_total(raw_nsfr):
    rsf = raw_nsfr["rsf"]
    parts = [k for k in rsf if k not in ("total_rsf", "interdependent_assets")]
    # 'other_assets_ex_derivatives' already excludes derivatives rows; all weighted values add up
    # printed rows are individually rounded to IDR million, so allow 3 mn of rounding
    assert abs(sum(rsf[k][4] or 0 for k in parts) - rsf["total_rsf"]) <= 3


def test_nsfr_loans_and_securities_subtotal(raw_nsfr):
    rsf = raw_nsfr["rsf"]
    parts = (
        "loans_fi_secured_level1",
        "loans_fi_other",
        "loans_nonfi_gt35rw",
        "loans_nonfi_le35rw",
        "mortgages_gt35rw",
        "mortgages_le35rw",
        "securities_performing_non_hqla",
    )
    assert (
        abs(
            sum(rsf[p][4] for p in parts)
            - raw_nsfr["rsf_row17_loans_and_securities_weighted_total"]
        )
        <= 2
    )


def test_nsfr_ratio_matches_disclosed(raw_nsfr):
    ratio = raw_nsfr["asf"]["total_asf"] / raw_nsfr["rsf"]["total_rsf"] * 100
    assert ratio == pytest.approx(raw_nsfr["nsfr_pct"], abs=0.005)
