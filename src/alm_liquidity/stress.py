"""Stress scenarios, survival horizon and contingency funding plan (CFP) actions.

Scenario shocks and CFP sizes are derived from sourced data where a source exists
(stress_calibration.py -> data/processed/stress_calibration.yaml); the rest are labelled design
assumptions. The regulatory mechanics (run-off rates,
inflow cap, ASF factors) come from params.py.

Survival horizon: the net cash outflow of the scenario over 30 days is spread over days with a
geometric daily profile (share of day d proportional to rho^(d-1)); survival is the first day on
which cumulative net outflow exceeds the HQLA stock. Beyond day 30 the outflow continues at the
average daily 30-day rate (a deliberately simple, conservative tail).
"""

from dataclasses import dataclass, replace
from typing import List, Optional

import numpy as np

from . import calibration as cal
from . import lcr as lcr_mod
from . import params
from .schemas import BankDataset, CfpSpec, StressAssumptions, StressScenarioSpec


@dataclass(frozen=True)
class LiquidityState:
    """A bank position: HQLA stock, weighted LCR flows and ASF / RSF (IDR bn)."""

    hqla: float
    outflows: float
    inflows: float
    asf: float
    rsf: float

    @property
    def lcr_result(self) -> lcr_mod.LcrResult:
        return lcr_mod.compute_lcr_from_totals(self.hqla, self.outflows, self.inflows)

    @property
    def lcr(self) -> float:
        return self.lcr_result.lcr

    @property
    def nsfr(self) -> float:
        return self.asf / self.rsf


def baseline_state(dataset: BankDataset) -> LiquidityState:
    """Calibrated Q3 2026 bank-only position."""
    stock = cal.hqla_base_stock(dataset)
    out, inf = cal.flow_lines(dataset)
    nsfr = cal.calibrate_nsfr(dataset)["result"]
    return LiquidityState(
        stock.total_post_cap,
        lcr_mod.total_weighted(out),
        lcr_mod.total_weighted(inf),
        nsfr.asf,
        nsfr.rsf,
    )


def daily_profile(rho: float, days: int = 30) -> np.ndarray:
    """Share of the 30-day outflow falling on each day; sums to one (geometric decay)."""
    if not 0 < rho < 1:
        raise ValueError("rho must be in (0, 1)")
    w = rho ** np.arange(days)
    return w / w.sum()


def cumulative_outflow_path(
    net_outflow_30d: float, rho: float, horizon_days: int = 30, total_days: int = 365
) -> np.ndarray:
    """Cumulative net outflow by day 1..total_days (day-30 total = net_outflow_30d)."""
    head = np.cumsum(daily_profile(rho, horizon_days)) * net_outflow_30d
    tail_rate = net_outflow_30d / horizon_days
    extra = np.arange(1, total_days - horizon_days + 1) * tail_rate
    return np.concatenate([head, head[-1] + extra])


def survival_days(
    hqla: float,
    net_outflow_30d: float,
    rho: float,
    horizon_days: int = 30,
    cap_days: int = 365,
) -> float:
    """Days until cumulative net outflow exceeds HQLA (linear within the day; capped)."""
    path = cumulative_outflow_path(net_outflow_30d, rho, horizon_days, cap_days)
    over = np.nonzero(path > hqla)[0]
    if over.size == 0:
        return float(cap_days)
    d = int(over[0])
    prev = path[d - 1] if d > 0 else 0.0
    return float(d + (hqla - prev) / (path[d] - prev))


def apply_scenario(
    dataset: BankDataset, spec: StressScenarioSpec, base: Optional[LiquidityState] = None
) -> tuple:
    """Return (stressed LiquidityState, details dict)."""
    base = base or baseline_state(dataset)
    rows = {r.category: r for r in dataset.lcr.outflows}
    hqla = base.hqla
    outflows = base.outflows
    asf = base.asf
    details = {}

    # (1) Concentrated large-depositor withdrawal: pool = operational + non-operational deposits.
    pool_cats = ("corp_operational", "corp_non_operational")
    pool_unw = sum(rows[c].unweighted_idr_bn for c in pool_cats)
    pool_w = sum(rows[c].weighted_idr_bn for c in pool_cats)
    withdrawn = (
        pool_unw
        * spec.large_depositor_share_of_corp_deposits_dec
        * spec.large_depositor_withdrawal_dec
    )
    already = (
        pool_w
        * spec.large_depositor_share_of_corp_deposits_dec
        * spec.large_depositor_withdrawal_dec
    )
    outflows += withdrawn - already
    asf -= withdrawn * params.ASF_FACTORS["corp_operational"]["lt_6m"]  # 50% for the pool
    details["large_depositor_withdrawn_idr_bn"] = withdrawn

    # (2) Higher retail run-off.
    extra_retail = 0.0
    for cat, asf_f in (("retail_stable", 0.95), ("retail_less_stable", 0.90)):
        r = rows[cat]
        stressed_rate = min((r.implied_rate_dec or 0.0) * spec.retail_runoff_multiplier, 1.0)
        extra_w = r.unweighted_idr_bn * (stressed_rate - (r.implied_rate_dec or 0.0))
        extra_retail += extra_w
        outflows += extra_w
        asf -= extra_w * asf_f
    details["extra_retail_runoff_idr_bn"] = extra_retail

    # (3) Higher drawdown of credit and liquidity facilities.
    fac = rows["credit_liquidity_facilities"]
    fac_rate = fac.implied_rate_dec or 0.0
    stressed = min(fac_rate * spec.facility_runoff_multiplier, 1.0)
    outflows += fac.unweighted_idr_bn * (stressed - fac_rate)

    # (4) SBN market haircut widening on the government-securities share of HQLA.
    sbn_share = dataset.hqla_composition_consolidated.government_securities_share_dec
    sbn_value = sbn_share * base.hqla
    hqla -= sbn_value * spec.sbn_mtm_haircut_dec
    details["sbn_value_idr_bn"] = sbn_value

    state = replace(base, hqla=hqla, outflows=outflows, asf=asf)
    return state, details


def scenario_result(
    dataset: BankDataset, spec: StressScenarioSpec, assumptions: StressAssumptions
) -> dict:
    state, details = apply_scenario(dataset, spec)
    res = state.lcr_result
    path = cumulative_outflow_path(
        res.net_outflows,
        spec.daily_decay_rho,
        assumptions.horizon_days,
        assumptions.survival_cap_days,
    )
    surv = survival_days(
        state.hqla,
        res.net_outflows,
        spec.daily_decay_rho,
        assumptions.horizon_days,
        assumptions.survival_cap_days,
    )
    return {
        "name": spec.name,
        "lcr": res.lcr,
        "nsfr": state.nsfr,
        "survival_days": surv,
        "hqla_used": min(res.net_outflows, state.hqla),
        "hqla_post_shock": state.hqla,
        "net_outflows": res.net_outflows,
        "inflow_cap_binding": res.inflow_cap_binding,
        "cumulative_outflow_path": path.tolist(),
        "details": details,
    }


# --- CFP actions --------------------------------------------------------------------------------


def action_repo_sbn(state: LiquidityState, dataset: BankDataset, cfp: CfpSpec) -> tuple:
    """Term repo of SBN with Bank Indonesia / interbank (term beyond 30 days).

    Pledged SBN leaves the unencumbered HQLA stock; the cash raised (collateral value x (1 -
    repo haircut)) is Level 1. Net HQLA change is therefore minus the haircut, so the action is
    LCR-neutral-to-slightly-negative: its value is cash without a market sale, not a higher LCR.
    Returns (new_state, liquidity_raised_idr_bn).
    """
    sbn_share = dataset.hqla_composition_consolidated.government_securities_share_dec
    collateral_value = cfp.repo_share_of_sbn_holdings_dec * sbn_share * state.hqla
    cash = collateral_value * (1.0 - cfp.repo_haircut_dec)
    return replace(state, hqla=state.hqla - collateral_value + cash), cash


def action_renewal_cut(state: LiquidityState, dataset: BankDataset, cfp: CfpSpec) -> LiquidityState:
    """Stop rolling over a share of maturing performing loans.

    The LCR template assumes part of maturing performing loans is rolled over (implied inflow
    rate below 100%). Cutting renewals raises the inflow rate on that share to 100%; the loans
    that run off lower RSF at the 50% factor for loans below one year.
    """
    perf = next(r for r in dataset.lcr.inflows if r.category == "performing")
    extra_inflow = cfp.loan_renewal_cut_share_dec * (perf.unweighted_idr_bn - perf.weighted_idr_bn)
    run_off_amount = extra_inflow
    rsf_factor = params.RSF_FACTORS["loans_nonfi_gt35rw"]["lt_6m"]
    return replace(
        state,
        inflows=state.inflows + extra_inflow,
        rsf=state.rsf - run_off_amount * rsf_factor,
    )


def action_td_valas(state: LiquidityState, cfp: CfpSpec) -> LiquidityState:
    """Mobilise foreign-currency time deposits (IDR-equivalent, tenor beyond 30 days).

    Cash is held as Level 1 (HQLA up), no run-off inside the 30-day horizon, ASF credited at the
    corporate factor of the tenor bucket.
    """
    d = cfp.td_valas_mobilisation_idr_bn
    asf_factor = params.ASF_FACTORS["corp_nonfi_other"][cfp.td_valas_tenor]
    return replace(state, hqla=state.hqla + d, asf=state.asf + d * asf_factor)


def cfp_ladder(
    dataset: BankDataset,
    assumptions: StressAssumptions,
    scenario: StressScenarioSpec,
) -> dict:
    """Marginal and cumulative LCR / NSFR impact of each CFP action on a stressed state."""
    state, _ = apply_scenario(dataset, scenario)
    cfp = assumptions.cfp
    actions: List[tuple] = [
        ("Term repo of SBN with BI / interbank", "repo"),
        ("Stop rolling over maturing performing loans", "renewal"),
        ("TD Valas mobilisation", "td"),
    ]

    def apply(name: str, s: LiquidityState) -> tuple:
        if name == "repo":
            ns, cash = action_repo_sbn(s, dataset, cfp)
            return ns, cash
        if name == "renewal":
            return action_renewal_cut(s, dataset, cfp), 0.0
        return action_td_valas(s, cfp), cfp.td_valas_mobilisation_idr_bn

    out = []
    cumulative = state
    for label, key in actions:
        single, liquidity = apply(key, state)
        cumulative, _ = apply(key, cumulative)
        out.append(
            {
                "action": label,
                "key": key,
                "standalone_lcr_impact_pp": (single.lcr - state.lcr) * 100.0,
                "standalone_nsfr_impact_pp": (single.nsfr - state.nsfr) * 100.0,
                "cumulative_lcr": cumulative.lcr,
                "cumulative_nsfr": cumulative.nsfr,
                "liquidity_raised_idr_bn": liquidity,
                "hqla_change_idr_bn": single.hqla - state.hqla,
                "counted_inflows_change_idr_bn": single.inflows - state.inflows,
                "asf_change_idr_bn": single.asf - state.asf,
                "rsf_change_idr_bn": single.rsf - state.rsf,
            }
        )
    return {
        "scenario": scenario.name,
        "pre_action_lcr": state.lcr,
        "pre_action_nsfr": state.nsfr,
        "actions": out,
        "post_action_lcr": cumulative.lcr,
        "post_action_nsfr": cumulative.nsfr,
        "pre_action_hqla_shortfall_to_100pct_idr_bn": max(
            state.lcr_result.net_outflows - state.hqla, 0.0
        ),
        "post_action_hqla_shortfall_to_100pct_idr_bn": max(
            cumulative.lcr_result.net_outflows - cumulative.hqla, 0.0
        ),
    }
