"""Rebuild the disclosed Q3 2026 LCR / NSFR templates with the engine and report the gaps."""

from typing import Dict, List

from . import hqla as hq
from . import lcr as lcr_mod
from . import nsfr as nsfr_mod
from .schemas import BankDataset


def flow_lines(dataset: BankDataset) -> tuple:
    """Disclosed template -> FlowLine objects at the *implied* (weighted/unweighted) rate."""
    out = [
        lcr_mod.FlowLine(r.code, r.label, r.category, r.unweighted_idr_bn, r.implied_rate_dec or 0)
        for r in dataset.lcr.outflows
    ]
    inf = [
        lcr_mod.FlowLine(r.code, r.label, r.category, r.unweighted_idr_bn, r.implied_rate_dec or 0)
        for r in dataset.lcr.inflows
    ]
    return out, inf


def classify_rates(dataset: BankDataset) -> List[dict]:
    """For each line: implied rate, statutory range, inside-range flag, single-rate flag."""
    rows = []
    for kind, lines in (("outflow", dataset.lcr.outflows), ("inflow", dataset.lcr.inflows)):
        for r in lines:
            lo, hi = lcr_mod.statutory_range(r.category, kind)
            rate = r.implied_rate_dec or 0.0
            rows.append(
                {
                    "code": r.code,
                    "kind": kind,
                    "category": r.category,
                    "unweighted_idr_bn": r.unweighted_idr_bn,
                    "weighted_idr_bn": r.weighted_idr_bn,
                    "implied_rate_dec": rate,
                    "statutory_min": lo,
                    "statutory_max": hi,
                    "inside_statutory_range": lcr_mod.rate_within_statutory(
                        r.category, rate, kind, tol=1e-4
                    ),
                    "single_statutory_rate": lo == hi,
                }
            )
    return rows


def hqla_base_stock(dataset: BankDataset) -> hq.HqlaStock:
    """Disclosed HQLA treated as Level 1 (government securities, BI placements and cash are all
    Level 1 under POJK 42/2015 Pasal 10). The disclosure gives no Level 2 amount; see DECISIONS.
    """
    return hq.hqla_stock(dataset.lcr.hqla_total_idr_bn, 0.0, 0.0)


def hqla_residual_sensitivity(dataset: BankDataset, residual_level: str) -> hq.HqlaStock:
    """Hypothetical: the unexplained residual share of HQLA is Level 2A or Level 2B (post
    haircut) rather than Level 1. Shows how the caps would bind. Not a disclosed fact."""
    comp = dataset.hqla_composition_consolidated
    total = dataset.lcr.hqla_total_idr_bn
    l1 = (comp.government_securities_share_dec + comp.bi_placements_share_dec) * total
    resid = comp.residual_share_dec * total
    if residual_level == "L2A":
        return hq.hqla_stock(l1, resid, 0.0)
    if residual_level == "L2B":
        return hq.hqla_stock(l1, 0.0, resid)
    raise ValueError("residual_level must be L2A or L2B")


def calibrate_lcr(dataset: BankDataset) -> dict:
    out, inf = flow_lines(dataset)
    stock = hqla_base_stock(dataset)
    res = lcr_mod.compute_lcr(stock.total_post_cap, out, inf)
    lowest, highest = lcr_mod.lcr_envelope(
        stock.total_post_cap,
        {r.category: r.unweighted_idr_bn for r in dataset.lcr.outflows},
        {r.category: r.unweighted_idr_bn for r in dataset.lcr.inflows},
    )
    return {
        "stock": stock,
        "result": res,
        "disclosed_lcr": dataset.lcr.disclosed_lcr_dec,
        "difference_pp": (res.lcr - dataset.lcr.disclosed_lcr_dec) * 100.0,
        "envelope_lowest": lowest,
        "envelope_highest": highest,
        "rates": classify_rates(dataset),
    }


def nsfr_inputs(dataset: BankDataset, back_solve: bool = True) -> tuple:
    """(asf_items, asf_passthrough, rsf_items, rsf_passthrough). Without back-solve the derived
    FI/central-bank funding is folded back into 'other corporate funding' at 50%."""
    asf_items: Dict[str, Dict[str, float]] = {}
    for row in dataset.nsfr.asf_rows:
        asf_items[row.category] = dict(row.buckets_idr_bn)
    if not back_solve:
        fi = asf_items.pop("fi_cb_funding", {})
        corp = asf_items["corp_nonfi_other"]
        corp["lt_6m"] = corp.get("lt_6m", 0.0) + fi.get("lt_6m", 0.0)
    rsf_items: Dict[str, Dict[str, float]] = {}
    rsf_pass: Dict[str, float] = {}
    for row in dataset.nsfr.rsf_rows:
        if row.kind == "passthrough":
            rsf_pass[row.category] = row.weighted_disclosed_idr_bn
        else:
            rsf_items[row.category] = dict(row.buckets_idr_bn)
    return asf_items, {}, rsf_items, rsf_pass


def calibrate_nsfr(dataset: BankDataset, back_solve: bool = True) -> dict:
    asf_items, asf_pass, rsf_items, rsf_pass = nsfr_inputs(dataset, back_solve)
    asf = nsfr_mod.compute_asf(asf_items, weighted_passthrough=asf_pass)
    rsf = nsfr_mod.compute_rsf(rsf_items, weighted_passthrough=rsf_pass)
    res = nsfr_mod.compute_nsfr(asf, rsf)
    passthrough_total = sum(rsf_pass.values())
    return {
        "result": res,
        "disclosed_nsfr": dataset.nsfr.disclosed_nsfr_dec,
        "difference_pp": (res.nsfr - dataset.nsfr.disclosed_nsfr_dec) * 100.0,
        "rsf_rebuilt_share": 1.0 - passthrough_total / res.rsf,
        "rsf_passthrough_idr_bn": passthrough_total,
        "back_solve": back_solve,
    }


def nsfr_row_reconciliation(dataset: BankDataset) -> List[dict]:
    """Model weighted value vs disclosed weighted value per factor row."""
    asf_items, _, rsf_items, _ = nsfr_inputs(dataset, back_solve=False)
    rows = []
    for side, items, disclosed_rows, factors in (
        ("ASF", asf_items, dataset.nsfr.asf_rows, None),
        ("RSF", rsf_items, dataset.nsfr.rsf_rows, None),
    ):
        disclosed = {r.category: r.weighted_disclosed_idr_bn for r in disclosed_rows}
        from . import params

        table = params.ASF_FACTORS if side == "ASF" else params.RSF_FACTORS
        for cat, buckets in items.items():
            model = nsfr_mod.weighted_amount(buckets, table[cat])
            rows.append(
                {
                    "side": side,
                    "category": cat,
                    "model_weighted_idr_bn": model,
                    "disclosed_weighted_idr_bn": disclosed[cat],
                    "gap_idr_bn": model - disclosed[cat],
                }
            )
    return rows
