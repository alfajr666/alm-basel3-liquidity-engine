import yaml
import pytest

from alm_liquidity import stress as st
from alm_liquidity.stress_calibration import (
    bi_repo_haircut,
    load_raw,
    par_mod_duration,
    rupiah_govbond_buckets,
    derive,
)


def test_govbond_buckets_add_to_printed_totals(root):
    bank, _ = load_raw(root / "data/raw")
    cats = bank["rupiah_government_bonds_by_remaining_maturity"]
    for c in cats.values():
        assert sum(v for k, v in c.items() if k != "total") == c["total"]
    assert sum(rupiah_govbond_buckets(bank).values()) == sum(c["total"] for c in cats.values())


def test_deposit_components_add_to_printed_total(root):
    bank, _ = load_raw(root / "data/raw")
    d = bank["customer_deposits"]
    assert d["demand"] + d["savings"] + d["time"] == d["total"]


def test_par_duration_hand_example():
    # 1-year par bond, 6% semi-annual: (1 - 1.03^-2) / 0.06
    assert par_mod_duration(0.06, 1.0) == pytest.approx((1 - 1.03**-2) / 0.06)


def test_repo_haircut_is_within_bi_schedule(root):
    bank, src = load_raw(root / "data/raw")
    h = bi_repo_haircut(rupiah_govbond_buckets(bank), src)
    assert 0.02 <= h <= 0.075


def test_committed_calibration_matches_fresh_derivation(root, dataset):
    pool = sum(
        r.unweighted_idr_bn
        for r in dataset.lcr.outflows
        if r.category in ("corp_operational", "corp_non_operational")
    )
    hqla = st.baseline_state(dataset).hqla
    share = dataset.hqla_composition_consolidated.government_securities_share_dec
    fresh, prov = derive(root / "data/raw", pool, hqla, share)
    committed = yaml.safe_load((root / "data/processed/stress_calibration.yaml").read_text())
    assert committed["scenarios"] == fresh["scenarios"]
    assert committed["cfp"] == fresh["cfp"]
    assert prov["plm_repo_collateral_idr_bn"] == pytest.approx(
        0.04 * prov["rupiah_dpk_consolidated_idr_bn"]
    )
