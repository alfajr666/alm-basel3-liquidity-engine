"""HQLA classification, haircuts and the Basel composition caps.

Stock of HQLA = L1 + L2A + L2B - Adjustment for 15% cap - Adjustment for 40% cap
(BCBS LCR30.38-30.39; POJK 42/2015 Pasal 7(3)-(5), Lampiran I).

Amounts are IDR bn. Pure functions: no I/O.
"""

from dataclasses import dataclass

from . import params


@dataclass(frozen=True)
class HqlaStock:
    """Result of the HQLA calculation (all IDR bn, post haircut)."""

    level1: float
    level2a: float
    level2b: float
    adjustment_15pct_cap: float
    adjustment_40pct_cap: float
    total_post_cap: float

    @property
    def level2_post_cap(self) -> float:
        return self.level2a + self.level2b - self.adjustment_15pct_cap - self.adjustment_40pct_cap

    @property
    def level2a_post_cap(self) -> float:
        """Level 2A left after the 40% adjustment (taken from Level 2A first)."""
        return max(self.level2a - self.adjustment_40pct_cap, 0.0)

    @property
    def level2b_post_cap(self) -> float:
        """Level 2B left after the 15% adjustment and any spill-over of the 40% adjustment."""
        spill = max(self.adjustment_40pct_cap - self.level2a, 0.0)
        return max(self.level2b - self.adjustment_15pct_cap - spill, 0.0)


def classify_asset(rating_class: str) -> str:
    """Map an asset class label to its HQLA level.

    Labels: cash, bi_placement, sovereign_0rw -> L1; sovereign_20rw, corp_aa_minus -> L2A;
    rmbs_aa, corp_bbb, equity_listed, pse_50rw -> L2B. POJK 42/2015 Pasal 10-12 (POJK 19/2024).
    """
    table = {
        "cash": "L1",
        "bi_placement": "L1",
        "sovereign_0rw": "L1",
        "sovereign_20rw": "L2A",
        "pse_20rw": "L2A",
        "corp_aa_minus": "L2A",
        "rmbs_aa": "L2B_RMBS",
        "corp_bbb": "L2B_OTHER",
        "pse_50rw": "L2B_OTHER",
        "equity_listed": "L2B_OTHER",
    }
    try:
        return table[rating_class]
    except KeyError as exc:
        raise ValueError(f"unclassified asset class: {rating_class}") from exc


def apply_haircut(market_value_idr_bn: float, haircut_key: str) -> float:
    """Market value after the regulatory haircut."""
    return market_value_idr_bn * (1.0 - params.HAIRCUT[haircut_key].value)


def cap_adjustments(
    adj_l1: float,
    adj_l2a: float,
    adj_l2b: float,
    l2b_cap: float = params.L2B_CAP_SHARE.value,
    l2_cap: float = params.L2_CAP_SHARE.value,
) -> tuple:
    """Adjustment for the 15% (Level 2B) and 40% (Level 2) caps.

    Inputs are the *adjusted* amounts (post haircut, after unwinding secured funding and
    lending maturing within 30 days). With c15 = 15%, c40 = 40%:

    adj15 = max(L2B - c15/(1-c15) * (L1 + L2A), L2B - c15/(1-c40) * L1, 0)
    adj40 = max(L2A + L2B - adj15 - (c40/(1-c40)) * L1, 0)

    For the standard 15%/40% caps these are 15/85, 15/60 and 2/3 (LCR30.35-30.36).
    """
    for name, v in (("L1", adj_l1), ("L2A", adj_l2a), ("L2B", adj_l2b)):
        if v < 0:
            raise ValueError(f"negative adjusted amount for {name}")
    adj15 = max(
        adj_l2b - l2b_cap / (1.0 - l2b_cap) * (adj_l1 + adj_l2a),
        adj_l2b - l2b_cap / (1.0 - l2_cap) * adj_l1,
        0.0,
    )
    adj40 = max(adj_l2a + adj_l2b - adj15 - l2_cap / (1.0 - l2_cap) * adj_l1, 0.0)
    return adj15, adj40


def hqla_stock(
    level1: float,
    level2a: float,
    level2b: float,
    unwind_l1: float = 0.0,
    unwind_l2a: float = 0.0,
    unwind_l2b: float = 0.0,
) -> HqlaStock:
    """Stock of HQLA after caps.

    level1 / level2a / level2b: post-haircut holdings (IDR bn).
    unwind_*: post-haircut change that unwinding secured funding / lending / collateral swaps
    maturing within 30 days would cause in the holding of that level (positive when collateral
    pledged in secured funding comes back, negative when collateral received in secured lending
    and counted in the stock leaves). The caps are tested on holding + unwind, but are applied to
    the actual holdings, as Basel prescribes.
    """
    adj_l1 = level1 + unwind_l1
    adj_l2a = level2a + unwind_l2a
    adj_l2b = level2b + unwind_l2b
    adj15, adj40 = cap_adjustments(adj_l1, adj_l2a, adj_l2b)
    total = level1 + level2a + level2b - adj15 - adj40
    return HqlaStock(level1, level2a, level2b, adj15, adj40, total)


def build_stock_from_market_values(mv_idr_bn: dict, unwind_post_haircut: dict = None) -> HqlaStock:
    """Apply haircuts to market values keyed by haircut key (L1, L2A, L2B_RMBS, L2B_OTHER)."""
    pc = {k: apply_haircut(v, k) for k, v in mv_idr_bn.items()}
    l1 = pc.get("L1", 0.0)
    l2a = pc.get("L2A", 0.0)
    l2b = pc.get("L2B_RMBS", 0.0) + pc.get("L2B_OTHER", 0.0)
    u = unwind_post_haircut or {}
    return hqla_stock(l1, l2a, l2b, u.get("L1", 0.0), u.get("L2A", 0.0), u.get("L2B", 0.0))
