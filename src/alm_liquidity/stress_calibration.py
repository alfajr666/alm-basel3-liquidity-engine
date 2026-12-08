"""Derive the stress and CFP calibration from sourced data.

Inputs (all in data/raw, see SOURCES.md):
- Bank Mandiri consolidated 30 Sep 2026 financial statements: customer deposits, foreign-currency
  deposits, related-party (government / SOE) deposits, rupiah government bonds by remaining
  maturity (mandiri_deposits_govbonds_2026q3_consolidated_idr_mn.json).
- Bank Indonesia haircuts for monetary operations (PADG 22/2025), the PLM repo cap (PADG 23/2025),
  the 2013 SBN sell-off size (ADB) and the May 1998 run on BCA (stress_calibration_sources.json).

Parameters with no public source (daily outflow profile, retail and facility run-off multipliers,
loan-renewal cut, TD Valas size) stay as labelled design assumptions in DESIGN_ASSUMPTIONS.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

BUCKETS = ("lt_1y", "1y_5y", "5y_10y", "gt_10y")
# Representative remaining maturity per bucket (years): a convention, used only for duration.
BUCKET_TENOR_YEARS = {"lt_1y": 0.5, "1y_5y": 3.0, "5y_10y": 7.5, "gt_10y": 15.0}

DESIGN_ASSUMPTIONS = {
    "daily_decay_rho": {"A": 0.97, "B": 0.85, "C": 0.93, "D": 0.85},
    "retail_runoff_multiplier_market_wide": 2.0,
    "facility_runoff_multiplier_market_wide": 1.5,
    "loan_renewal_cut_share_dec": 0.20,
    "td_valas_mobilisation_idr_bn": 30000.0,
    "td_valas_tenor": "6m_to_1y",
}


def load_raw(raw_dir: Path) -> tuple:
    bank = json.loads(
        (raw_dir / "mandiri_deposits_govbonds_2026q3_consolidated_idr_mn.json").read_text()
    )
    src = json.loads((raw_dir / "stress_calibration_sources.json").read_text())
    return bank, src


def rupiah_govbond_buckets(bank: dict) -> dict:
    """Rupiah government bonds by remaining maturity, summed over accounting categories (IDR mn)."""
    cats = bank["rupiah_government_bonds_by_remaining_maturity"].values()
    return {b: float(sum(c[b] for c in cats)) for b in BUCKETS}


def par_mod_duration(yield_dec: float, tenor_years: float, freq: int = 2) -> float:
    """Modified duration of a par bond: (1/y) * (1 - (1 + y/f)^(-f*T))."""
    return (1.0 - (1.0 + yield_dec / freq) ** (-freq * tenor_years)) / yield_dec


def bucket_durations(src: dict) -> dict:
    curve = src["sbn_yield_curve_for_duration"]["par_yield_pct"]
    t = np.array([float(k) for k in curve])
    y = np.array(list(curve.values())) / 100.0
    out = {}
    for b, tenor in BUCKET_TENOR_YEARS.items():
        out[b] = par_mod_duration(float(np.interp(tenor, t, y)), tenor)
    return out


def bi_repo_haircut(buckets: dict, src: dict) -> float:
    """Balance-weighted BI haircut on the rupiah government bond book (SUN schedule)."""
    h = src["bi_monetary_operation_haircuts"]["sun"]
    by_bucket = {
        "lt_1y": h["lt_1y"],
        "1y_5y": h["1y_5y"],
        "5y_10y": h["gt_5y"],
        "gt_10y": h["gt_5y"],
    }
    total = sum(buckets.values())
    return sum(buckets[b] * by_bucket[b] for b in BUCKETS) / total


def sbn_mtm_haircut(buckets: dict, src: dict) -> tuple:
    """Price loss on the rupiah government bond book for the 2013 sell-off (low end, bps).

    Returns (haircut_dec, weighted_modified_duration).
    """
    d = bucket_durations(src)
    total = sum(buckets.values())
    dur = sum(buckets[b] * d[b] for b in BUCKETS) / total
    shock = src["sbn_yield_shock_2013"]["low_bps"] / 1e4
    return dur * shock, dur


def derive(raw_dir: Path, corp_pool_unweighted_idr_bn: float, hqla_idr_bn: float, sbn_share: float):
    """Return (assumptions dict matching StressAssumptions, provenance dict)."""
    bank, src = load_raw(raw_dir)
    dep = bank["customer_deposits"]
    fx = bank["customer_deposits_fx"]
    rp_dpk_bn = (dep["total"] - sum(fx.values())) / 1e3
    related_bn = sum(bank["related_party_deposits"].values()) / 1e3
    buckets = rupiah_govbond_buckets(bank)

    concentrated_share = min(related_bn / corp_pool_unweighted_idr_bn, 1.0)
    run_rate = src["deposit_run_bca_1998"]["share_of_deposits_withdrawn"]
    mtm, dur = sbn_mtm_haircut(buckets, src)
    repo_haircut = bi_repo_haircut(buckets, src)
    repo_collateral_bn = src["plm"]["repo_cap_of_rupiah_dpk"] * rp_dpk_bn
    repo_share = min(repo_collateral_bn / (sbn_share * hqla_idr_bn), 1.0)
    da = DESIGN_ASSUMPTIONS
    rho = da["daily_decay_rho"]

    def scen(name, key, share, wd, haircut, retail, fac):
        return {
            "name": name,
            "large_depositor_share_of_corp_deposits_dec": share,
            "large_depositor_withdrawal_dec": wd,
            "sbn_mtm_haircut_dec": haircut,
            "retail_runoff_multiplier": retail,
            "facility_runoff_multiplier": fac,
            "daily_decay_rho": rho[key],
        }

    rm, fm = (
        da["retail_runoff_multiplier_market_wide"],
        da["facility_runoff_multiplier_market_wide"],
    )
    assumptions = {
        "banner": (
            "Stress calibration: shock sizes from sourced data (Mandiri 30 Sep 2026 statements, "
            "BI PADG 22/2025 and 23/2025, ADB 2013, BCA 1998); daily profile, run-off "
            "multipliers, renewal cut and TD Valas size are labelled design assumptions."
        ),
        "horizon_days": 30,
        "survival_cap_days": 365,
        "scenarios": [
            scen("A. Regulatory baseline", "A", 0.0, 0.0, 0.0, 1.0, 1.0),
            scen(
                "B. Withdrawal of government and SOE-linked deposits",
                "B",
                concentrated_share,
                run_rate,
                0.0,
                1.0,
                1.0,
            ),
            scen(
                "C. Market-wide: 2013-size SBN sell-off and higher retail run-off",
                "C",
                0.0,
                0.0,
                mtm,
                rm,
                fm,
            ),
            scen("D. Combined (B and C)", "D", concentrated_share, run_rate, mtm, rm, fm),
        ],
        "cfp": {
            "repo_share_of_sbn_holdings_dec": repo_share,
            "repo_haircut_dec": repo_haircut,
            "loan_renewal_cut_share_dec": da["loan_renewal_cut_share_dec"],
            "td_valas_mobilisation_idr_bn": da["td_valas_mobilisation_idr_bn"],
            "td_valas_tenor": da["td_valas_tenor"],
        },
    }
    provenance = {
        "rupiah_dpk_consolidated_idr_bn": rp_dpk_bn,
        "related_party_deposits_consolidated_idr_bn": related_bn,
        "related_party_share_of_customer_deposits_dec": related_bn / (dep["total"] / 1e3),
        "corp_deposit_pool_bank_only_unweighted_idr_bn": corp_pool_unweighted_idr_bn,
        "large_depositor_share_of_corp_pool_dec": concentrated_share,
        "large_depositor_withdrawal_dec_source": "BCA May 1998 run, >35% of deposits",
        "rupiah_govbonds_by_bucket_idr_bn": {b: v / 1e3 for b, v in buckets.items()},
        "bucket_modified_duration": bucket_durations(src),
        "weighted_modified_duration": dur,
        "sbn_yield_shock_bps": src["sbn_yield_shock_2013"]["low_bps"],
        "sbn_mtm_haircut_dec": mtm,
        "bi_repo_haircut_weighted_dec": repo_haircut,
        "plm_repo_collateral_idr_bn": repo_collateral_bn,
        "design_assumptions": DESIGN_ASSUMPTIONS,
    }
    return assumptions, provenance
