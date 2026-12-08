"""Raw (as-printed IDR million) -> processed (IDR bn) transforms, loaders and validators."""

import json
from pathlib import Path
from typing import Optional

from .schemas import BankDataset

MN_PER_BN = 1000.0

LCR_OUTFLOW_MAP = {
    "3a_retail_stable": ("retail_stable", "Retail and small-business stable deposits"),
    "3b_retail_less_stable": ("retail_less_stable", "Retail and small-business less stable"),
    "4a_corp_operational": ("corp_operational", "Corporate operational deposits"),
    "4b_corp_non_operational": ("corp_non_operational", "Corporate non-operational funding"),
    "4c_unsecured_debt": ("unsecured_debt", "Own unsecured debt securities"),
    "5_secured_funding": ("secured_funding", "Secured funding"),
    "6a_derivatives": ("derivatives", "Derivative outflows"),
    "6b_increased_liquidity_needs": ("increased_liquidity_needs", "Increased liquidity needs"),
    "6c_loss_of_funding": ("loss_of_funding", "Loss of funding on structured products"),
    "6d_credit_liquidity_facilities": (
        "credit_liquidity_facilities",
        "Undrawn credit and liquidity facilities",
    ),
    "6e_other_contractual_lending": (
        "other_contractual_lending",
        "Other contractual lending obligations",
    ),
    "6f_contingent_funding": ("contingent_funding", "Other contingent funding obligations"),
    "6g_other_contractual_outflows": ("other_contractual_outflows", "Other contractual outflows"),
}
LCR_INFLOW_MAP = {
    "8_secured_lending_inflow": ("secured_lending", "Secured lending"),
    "9_performing_inflow": ("performing", "Fully performing exposures"),
    "10_other_inflow": ("other", "Other cash inflows (incl. derivative receivables)"),
}

ASF_CATEGORY_KIND = {
    "capital": "factor",
    "retail_stable": "factor",
    "retail_less_stable": "factor",
    "corp_operational": "factor",
    "corp_other": "split",
    "interdependent_liabilities": "factor",
    "other_liabilities_equity": "factor",
}
ASF_RENAME = {"other_liabilities_equity": "other_liabilities", "corp_other": "corp_nonfi_other"}
BUCKET_ORDER = ["no_maturity", "lt_6m", "6m_to_1y", "ge_1y"]


def _bn(x: Optional[float]) -> float:
    return 0.0 if x is None else x / MN_PER_BN


def _buckets(vals: list) -> dict:
    """First four entries of a raw row -> bucket dict in IDR bn (zeros dropped)."""
    out = {b: _bn(v) for b, v in zip(BUCKET_ORDER, vals[:4]) if v}
    return out


def derive_fi_cb_funding_lt6m(corp_other_row_mn: list) -> float:
    """Back-solve the financial-institution / central-bank funding (<6m, ASF 0%) hidden inside
    'other corporate funding' so the rebuilt weighted value equals the disclosed one.

    Assumptions (stated in METHODOLOGY): no-maturity balance at 0%, <6m and 6-12m non-FI at
    50%, >=1y at 100%. DERIVED, not disclosed.
    """
    nm, lt6, m6_12, ge1, weighted = corp_other_row_mn
    nm, lt6, m6_12, ge1, weighted = (v or 0 for v in (nm, lt6, m6_12, ge1, weighted))
    rebuilt_if_all_nonfi = lt6 * 0.5 + m6_12 * 0.5 + ge1 * 1.0
    x_mn = (rebuilt_if_all_nonfi - weighted) / 0.5
    if x_mn < 0 or x_mn > lt6:
        raise ValueError("back-solved FI/CB funding outside [0, <6m balance]")
    return x_mn / MN_PER_BN


def build_lcr_template(raw: dict) -> dict:
    rows = raw["rows"]
    outflows, inflows = [], []
    for code, (cat, label) in LCR_OUTFLOW_MAP.items():
        unw, w = rows.get(code, [None, None])
        if not unw:
            continue
        outflows.append(_flow_row(code, cat, label, unw, w))
    for code, (cat, label) in LCR_INFLOW_MAP.items():
        unw, w = rows.get(code, [None, None])
        if not unw:
            continue
        inflows.append(_flow_row(code, cat, label, unw, w))
    return {
        "hqla_total_idr_bn": raw["total_hqla"] / MN_PER_BN,
        "outflows": outflows,
        "inflows": inflows,
        "disclosed_outflows_weighted_idr_bn": raw["total_weighted_outflows"] / MN_PER_BN,
        "disclosed_inflows_weighted_idr_bn": raw["total_weighted_inflows"] / MN_PER_BN,
        "disclosed_net_outflows_idr_bn": raw["net_cash_outflows"] / MN_PER_BN,
        "disclosed_lcr_dec": raw["lcr_pct"] / 100.0,
    }


def _flow_row(code: str, cat: str, label: str, unw_mn: float, w_mn: Optional[float]) -> dict:
    w = w_mn or 0
    return {
        "code": code,
        "label": label,
        "category": cat,
        "unweighted_idr_bn": unw_mn / MN_PER_BN,
        "weighted_idr_bn": w / MN_PER_BN,
        "implied_rate_dec": w / unw_mn,
        "provenance": "disclosed",
    }


def build_nsfr_template(raw: dict) -> dict:
    asf_rows, rsf_rows = [], []
    fi_lt6 = derive_fi_cb_funding_lt6m(raw["asf"]["corp_other"])
    for cat, row in raw["asf"].items():
        if cat == "total_asf":
            continue
        weighted = _bn(row[4])
        buckets = _buckets(row)
        name = ASF_RENAME.get(cat, cat)
        if cat == "corp_other":
            buckets = dict(buckets)
            buckets["lt_6m"] = buckets["lt_6m"] - fi_lt6
            asf_rows.append(
                {
                    "category": name,
                    "kind": "factor",
                    "buckets_idr_bn": buckets,
                    "weighted_disclosed_idr_bn": 0.0,
                    "provenance": "derived",
                }
            )
            asf_rows.append(
                {
                    "category": "fi_cb_funding",
                    "kind": "factor",
                    "buckets_idr_bn": {"lt_6m": fi_lt6},
                    "weighted_disclosed_idr_bn": 0.0,
                    "provenance": "derived",
                }
            )
            # carry the disclosed weighted value on the first row for reconciliation
            asf_rows[-2]["weighted_disclosed_idr_bn"] = weighted
            continue
        asf_rows.append(
            {
                "category": name,
                "kind": "factor",
                "buckets_idr_bn": buckets,
                "weighted_disclosed_idr_bn": weighted,
                "provenance": "disclosed",
            }
        )
    passthrough = {"hqla_for_nsfr", "other_assets_ex_derivatives", "derivative_liabilities_gross"}
    passthrough |= {"off_balance_sheet"}
    for cat, row in raw["rsf"].items():
        if cat == "total_rsf":
            continue
        weighted = _bn(row[4])
        if cat in passthrough:
            rsf_rows.append(
                {
                    "category": cat,
                    "kind": "passthrough",
                    "buckets_idr_bn": {},
                    "weighted_disclosed_idr_bn": weighted,
                    "provenance": "disclosed",
                }
            )
        else:
            if cat == "derivative_assets":
                buckets = {"lt_6m": weighted}  # printed as one weighted value, factor 100%
            else:
                buckets = _buckets(row)
            rsf_rows.append(
                {
                    "category": cat,
                    "kind": "factor",
                    "buckets_idr_bn": buckets,
                    "weighted_disclosed_idr_bn": weighted,
                    "provenance": "disclosed",
                }
            )
    return {
        "asf_rows": asf_rows,
        "rsf_rows": rsf_rows,
        "disclosed_asf_idr_bn": raw["asf"]["total_asf"] / MN_PER_BN,
        "disclosed_rsf_idr_bn": raw["rsf"]["total_rsf"] / MN_PER_BN,
        "disclosed_nsfr_dec": raw["nsfr_pct"] / 100.0,
        "derived_fi_cb_funding_lt_6m_idr_bn": fi_lt6,
    }


def build_dataset(raw_dir: Path) -> dict:
    raw_dir = Path(raw_dir)

    def load(name: str) -> dict:
        return json.loads((raw_dir / name).read_text())

    lcr = load("mandiri_lcr_2026q3_bank_only_idr_mn.json")
    cons = load("mandiri_lcr_2026q3_consolidated_idr_mn.json")
    nsfr = load("mandiri_nsfr_2026q3_bank_only_idr_mn.json")
    nsfr_c = load("mandiri_nsfr_2026q3_consolidated_headline_idr_mn.json")
    bs = load("mandiri_balance_sheet_2026q3_idr_mn.json")
    # Shares quoted in the consolidated LCR report, qualitative assessment point 3.
    sbn, bi = 0.4413, 0.3330
    return {
        "bank": "PT Bank Mandiri (Persero) Tbk",
        "basis": "bank_only",
        "as_of": "2026-09-30",
        "units": "IDR bn",
        "lcr": build_lcr_template(lcr),
        "nsfr": build_nsfr_template(nsfr),
        "hqla_composition_consolidated": {
            "government_securities_share_dec": sbn,
            "bi_placements_share_dec": bi,
            "residual_share_dec": round(1 - sbn - bi, 10),
            "note": "Shares of consolidated HQLA (Rp 390.46 T), LCR report Q3 2026, qualitative"
            " assessment point 3. The residual (cash and any other securities) is not split by"
            " HQLA level in the disclosure.",
        },
        "balance_sheet": {
            "total_assets_idr_bn": bs["total_assets_bank_only"] / MN_PER_BN,
            "deposits_demand_idr_bn": bs["deposits_bank_only"]["demand"] / MN_PER_BN,
            "deposits_savings_idr_bn": bs["deposits_bank_only"]["savings"] / MN_PER_BN,
            "deposits_time_idr_bn": bs["deposits_bank_only"]["time"] / MN_PER_BN,
        },
        "consolidated_check": {
            "lcr_dec": cons["lcr_pct"] / 100.0,
            "hqla_idr_bn": cons["total_hqla"] / MN_PER_BN,
            "net_outflows_idr_bn": cons["net_cash_outflows"] / MN_PER_BN,
            "nsfr_dec": nsfr_c["nsfr_pct"] / 100.0,
            "asf_idr_bn": nsfr_c["total_asf_weighted"] / MN_PER_BN,
            "rsf_idr_bn": nsfr_c["total_rsf_weighted"] / MN_PER_BN,
        },
    }


def load_dataset(path: Path) -> BankDataset:
    """Load and validate the processed bank dataset."""
    return BankDataset.model_validate(json.loads(Path(path).read_text()))
