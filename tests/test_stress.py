import numpy as np
import pytest

from alm_liquidity import stress as st


def test_daily_profile_sums_to_one_and_decays():
    p = st.daily_profile(0.9)
    assert p.sum() == pytest.approx(1.0)
    assert np.all(np.diff(p) < 0)


def test_profile_rejects_bad_rho():
    with pytest.raises(ValueError):
        st.daily_profile(1.0)


def test_survival_uniform_limit_golden():
    # rho -> 1 is a flat profile: net outflow 60 over 30 days, HQLA 100 -> 50 days.
    assert st.survival_days(100.0, 60.0, 0.9999) == pytest.approx(50.0, abs=0.1)


def test_survival_is_capped_and_below_30_when_lcr_below_100():
    assert st.survival_days(1e9, 60.0, 0.9, cap_days=365) == 365.0
    assert st.survival_days(50.0, 100.0, 0.9) < 30.0


def test_cumulative_path_ends_30_day_total():
    path = st.cumulative_outflow_path(120.0, 0.9)
    assert path[29] == pytest.approx(120.0)
    assert np.all(np.diff(path) > 0)


def test_baseline_state_matches_calibration(dataset):
    s = st.baseline_state(dataset)
    assert s.lcr == pytest.approx(dataset.lcr.disclosed_lcr_dec, abs=1e-4)
    assert s.nsfr == pytest.approx(dataset.nsfr.disclosed_nsfr_dec, abs=1e-4)


def test_scenario_ordering(dataset, assumptions):
    res = {s.name[0]: st.scenario_result(dataset, s, assumptions) for s in assumptions.scenarios}
    assert res["A"]["lcr"] > res["B"]["lcr"] > res["D"]["lcr"]
    assert res["A"]["lcr"] > res["C"]["lcr"] > res["D"]["lcr"]
    assert res["A"]["nsfr"] > res["D"]["nsfr"]
    assert res["A"]["survival_days"] > res["B"]["survival_days"] > res["D"]["survival_days"]


def test_large_depositor_withdrawal_is_share_of_disclosed_pool(dataset, assumptions):
    spec = assumptions.scenarios[1]
    _, details = st.apply_scenario(dataset, spec)
    pool = sum(
        r.unweighted_idr_bn
        for r in dataset.lcr.outflows
        if r.category in ("corp_operational", "corp_non_operational")
    )
    assert details["large_depositor_withdrawn_idr_bn"] == pytest.approx(
        pool * spec.large_depositor_share_of_corp_deposits_dec * spec.large_depositor_withdrawal_dec
    )


def test_sbn_haircut_reduces_hqla_by_sourced_sbn_share(dataset, assumptions):
    spec = assumptions.scenarios[2]
    base = st.baseline_state(dataset)
    state, _ = st.apply_scenario(dataset, spec, base)
    share = dataset.hqla_composition_consolidated.government_securities_share_dec
    assert base.hqla - state.hqla == pytest.approx(base.hqla * share * spec.sbn_mtm_haircut_dec)


def test_cfp_actions_have_expected_signs(dataset, assumptions):
    ladder = st.cfp_ladder(dataset, assumptions, assumptions.scenarios[3])
    by_key = {a["key"]: a for a in ladder["actions"]}
    assert by_key["repo"]["standalone_lcr_impact_pp"] < 0  # swaps L1 for cash less haircut
    assert by_key["repo"]["liquidity_raised_idr_bn"] > 0
    assert by_key["renewal"]["standalone_lcr_impact_pp"] > 0
    assert by_key["renewal"]["standalone_nsfr_impact_pp"] > 0
    assert by_key["td"]["standalone_lcr_impact_pp"] > 0
    assert by_key["td"]["standalone_nsfr_impact_pp"] > 0
    assert ladder["post_action_lcr"] > ladder["pre_action_lcr"]


def test_repo_lcr_cost_equals_haircut_on_collateral(dataset, assumptions):
    base = st.baseline_state(dataset)
    new, cash = st.action_repo_sbn(base, dataset, assumptions.cfp)
    collateral = cash / (1 - assumptions.cfp.repo_haircut_dec)
    assert base.hqla - new.hqla == pytest.approx(collateral * assumptions.cfp.repo_haircut_dec)


def test_cfp_shortfall_shrinks_and_changes_are_consistent(dataset, assumptions):
    ladder = st.cfp_ladder(dataset, assumptions, assumptions.scenarios[3])
    assert ladder["pre_action_lcr"] < 1.0
    assert (
        ladder["post_action_hqla_shortfall_to_100pct_idr_bn"]
        < ladder["pre_action_hqla_shortfall_to_100pct_idr_bn"]
    )
    by_key = {a["key"]: a for a in ladder["actions"]}
    assert by_key["td"]["hqla_change_idr_bn"] == pytest.approx(
        assumptions.cfp.td_valas_mobilisation_idr_bn
    )
    assert by_key["renewal"]["counted_inflows_change_idr_bn"] == pytest.approx(
        -by_key["renewal"]["rsf_change_idr_bn"] / 0.5
    )
