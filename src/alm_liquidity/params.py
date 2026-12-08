"""Regulatory parameters, each with a citation (regulation, article, URL).

Rates and factors are decimals. Sources are listed in data/raw/SOURCES.md.
"""

from dataclasses import dataclass

POJK42 = "https://peraturan.go.id/files/ojk42-2015bt.pdf"
POJK19_2024 = "https://peraturan.go.id/filespengundangan/peraturan-ojk-no-19-tahun-2024.pdf"
POJK50 = "https://peraturan.go.id/files/ojk50-2017bt.pdf"
NSFR_ANNEX_DRAFT = (
    "https://ojk.go.id:443/id/regulasi/otoritas-jasa-keuangan/rancangan-regulasi/Documents/"
    "Lampiran%20RPOJK%20NSFR-%20Pedoman%20%20%20Perhitungan%20dan%20Penyusunan%20Laporan%20NSFR.pdf"
)
BCBS_LCR30 = "https://www.bis.org/basel_framework/chapter/LCR/30.htm"
BCBS_NSF30 = "https://www.bis.org/basel_framework/chapter/NSF/30.htm"


@dataclass(frozen=True)
class Param:
    """A regulatory parameter with its citation."""

    value: float
    cite: str
    url: str


# --- HQLA ---------------------------------------------------------------------------------
HAIRCUT = {
    "L1": Param(0.00, "POJK 42/2015 Pasal 10(2); retained by POJK 19/2024 Pasal 10", POJK42),
    "L2A": Param(0.15, "POJK 42/2015 Pasal 11(2)", POJK42),
    "L2B_RMBS": Param(0.25, "POJK 42/2015 Pasal 12(2); POJK 19/2024 Pasal 12(2)", POJK19_2024),
    "L2B_OTHER": Param(0.50, "POJK 42/2015 Pasal 12(2); POJK 19/2024 Pasal 12(2)", POJK19_2024),
}
L2_CAP_SHARE = Param(0.40, "POJK 42/2015 Pasal 7(3); BCBS LCR30.31", POJK42)
L2B_CAP_SHARE = Param(0.15, "POJK 42/2015 Pasal 7(4); BCBS LCR30.33", POJK42)
INFLOW_CAP_SHARE = Param(0.75, "POJK 42/2015 Pasal 41(3)", POJK42)
LCR_MINIMUM = Param(1.00, "POJK 42/2015 Pasal 2(4)", POJK42)
NSFR_MINIMUM = Param(1.00, "POJK 50/2017 Pasal 2(4)", POJK50)

# --- LCR run-off rates (outflows) ------------------------------------------------------------
# Each entry: (min_rate, max_rate, citation). A single-rate category has min == max.
# Mixed categories (operational, non-operational, facilities, contingent) carry the statutory
# range so a disclosed weighted/unweighted ratio can be checked to lie inside it.
RUNOFF = {
    "retail_stable": (0.05, 0.05, "POJK 42/2015 Pasal 17(2) and 20(2)"),
    "retail_less_stable": (0.10, 0.10, "POJK 42/2015 Pasal 18(2) and 21(2)"),
    "corp_operational": (0.05, 0.25, "POJK 42/2015 Pasal 24(4): 5% if LPS-insured, 25% if not"),
    "corp_non_operational": (
        0.20,
        1.00,
        "POJK 42/2015 Pasal 25(2): 20% insured / 40% uninsured non-financial corporates and"
        " sovereigns; 100% other entities",
    ),
    "unsecured_debt": (1.00, 1.00, "POJK 42/2015 Pasal 25(2)(c)"),
    "secured_funding": (0.00, 1.00, "POJK 42/2015 Pasal 26: 0/15/25/50/100% by collateral"),
    "derivatives": (1.00, 1.00, "POJK 42/2015 Pasal 28(5)"),
    "increased_liquidity_needs": (1.00, 1.00, "POJK 42/2015 Pasal 30-35"),
    "loss_of_funding": (1.00, 1.00, "POJK 42/2015 Pasal 36"),
    "credit_liquidity_facilities": (
        0.05,
        1.00,
        "POJK 42/2015 Pasal 37(1)-(2): credit 5/10/40/100%; liquidity 5/30/40/100%",
    ),
    "other_contractual_lending": (0.50, 1.00, "POJK 42/2015 Pasal 38"),
    "contingent_funding": (0.00, 0.50, "POJK 42/2015 Pasal 39(2): 0/3/5/50%"),
    "other_contractual_outflows": (1.00, 1.00, "POJK 42/2015 Pasal 40"),
}
RUNOFF_URL = POJK42

# --- LCR inflow rates -------------------------------------------------------------------------
INFLOW = {
    "secured_lending": (0.00, 1.00, "POJK 42/2015 Pasal 42(1): 0/15/25/50/100% by collateral"),
    "performing": (
        0.50,
        1.00,
        "POJK 42/2015 Pasal 44 (retail/SME 50%), 45 (financial institutions 100%), 46 (other 50%)",
    ),
    "other": (0.50, 1.00, "POJK 42/2015 Pasal 48(1) derivatives 100%, Pasal 49 other 50%"),
}
INFLOW_URL = POJK42

# --- NSFR factors ------------------------------------------------------------------------------
BUCKETS = ("no_maturity", "lt_6m", "6m_to_1y", "ge_1y")

# ASF factors by category and residual-maturity bucket.
ASF_FACTORS = {
    "capital": {"no_maturity": 1.0, "lt_6m": 0.0, "6m_to_1y": 0.0, "ge_1y": 1.0},
    "retail_stable": {"no_maturity": 0.95, "lt_6m": 0.95, "6m_to_1y": 0.95, "ge_1y": 1.0},
    "retail_less_stable": {"no_maturity": 0.90, "lt_6m": 0.90, "6m_to_1y": 0.90, "ge_1y": 1.0},
    "corp_operational": {"no_maturity": 0.50, "lt_6m": 0.50, "6m_to_1y": 0.50, "ge_1y": 0.50},
    "corp_nonfi_other": {"no_maturity": 0.0, "lt_6m": 0.50, "6m_to_1y": 0.50, "ge_1y": 1.0},
    "fi_cb_funding": {"no_maturity": 0.0, "lt_6m": 0.0, "6m_to_1y": 0.50, "ge_1y": 1.0},
    "interdependent_liabilities": {b: 0.0 for b in BUCKETS},
    "other_liabilities": {b: 0.0 for b in BUCKETS},
}
ASF_CITE = (
    "BCBS NSF30.10-30.14 (100/95/90/50/0%); OJK RPOJK NSFR Lampiran I sections III.B.1-5 and"
    " VII.A (draft; final Lampiran I of POJK 50/2017 not extractable); POJK 50/2017 Pasal 5(4)"
)
ASF_URL = NSFR_ANNEX_DRAFT

# RSF factors by category and bucket.
RSF_FACTORS = {
    "operational_deposits_at_fi": {b: 0.50 for b in BUCKETS},
    "loans_fi_secured_level1": {"no_maturity": 0.10, "lt_6m": 0.10, "6m_to_1y": 0.50, "ge_1y": 1.0},
    "loans_fi_other": {"no_maturity": 0.15, "lt_6m": 0.15, "6m_to_1y": 0.50, "ge_1y": 1.0},
    "loans_nonfi_gt35rw": {"no_maturity": 0.85, "lt_6m": 0.50, "6m_to_1y": 0.50, "ge_1y": 0.85},
    "loans_nonfi_le35rw": {"no_maturity": 0.65, "lt_6m": 0.50, "6m_to_1y": 0.50, "ge_1y": 0.65},
    "mortgages_gt35rw": {"no_maturity": 0.85, "lt_6m": 0.50, "6m_to_1y": 0.50, "ge_1y": 0.85},
    "mortgages_le35rw": {"no_maturity": 0.65, "lt_6m": 0.50, "6m_to_1y": 0.50, "ge_1y": 0.65},
    "securities_performing_non_hqla": {
        "no_maturity": 0.85,
        "lt_6m": 0.50,
        "6m_to_1y": 0.50,
        "ge_1y": 0.85,
    },
    "interdependent_assets": {b: 0.0 for b in BUCKETS},
    "derivative_assets": {b: 1.0 for b in BUCKETS},
    "hqla_level1": {b: 0.05 for b in BUCKETS},
    "hqla_level2a": {b: 0.15 for b in BUCKETS},
    "hqla_level2b": {b: 0.50 for b in BUCKETS},
}
RSF_CITE = (
    "OJK RPOJK NSFR Lampiran I section IV.D (draft) and VII.B; BCBS NSF30.17; factors for the"
    " Mandiri book re-derived against its disclosed weighted column (METHODOLOGY section 6)"
)
RSF_URL = NSFR_ANNEX_DRAFT
OFF_BALANCE_SHEET_RSF = Param(
    0.05, "OJK RPOJK NSFR Lampiran I section IV.E.3 (committed facilities 5%)", NSFR_ANNEX_DRAFT
)

# --- Helpers -----------------------------------------------------------------------------------


def all_cited_parameters() -> dict:
    """Flat map of parameter name -> (value, cite, url) for audit and tests."""
    out = {}
    for k, p in HAIRCUT.items():
        out[f"haircut.{k}"] = (p.value, p.cite, p.url)
    for name, p in (
        ("l2_cap_share", L2_CAP_SHARE),
        ("l2b_cap_share", L2B_CAP_SHARE),
        ("inflow_cap_share", INFLOW_CAP_SHARE),
        ("lcr_minimum", LCR_MINIMUM),
        ("nsfr_minimum", NSFR_MINIMUM),
        ("off_balance_sheet_rsf", OFF_BALANCE_SHEET_RSF),
    ):
        out[name] = (p.value, p.cite, p.url)
    for k, (lo, hi, cite) in RUNOFF.items():
        out[f"runoff.{k}"] = ((lo, hi), cite, RUNOFF_URL)
    for k, (lo, hi, cite) in INFLOW.items():
        out[f"inflow.{k}"] = ((lo, hi), cite, INFLOW_URL)
    for k, v in ASF_FACTORS.items():
        out[f"asf.{k}"] = (v, ASF_CITE, ASF_URL)
    for k, v in RSF_FACTORS.items():
        out[f"rsf.{k}"] = (v, RSF_CITE, RSF_URL)
    return out
