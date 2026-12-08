"""Net Stable Funding Ratio: ASF and RSF matrices by category and maturity bucket.

NSFR = available stable funding / required stable funding >= 100% (POJK 50/2017 Pasal 2(4)).
ASF = sum(carrying value x ASF factor); RSF = sum(carrying value x RSF factor) (Pasal 5(2)-(3)).
Amounts are IDR bn. Buckets: no_maturity, lt_6m, 6m_to_1y, ge_1y.
"""

from dataclasses import dataclass
from typing import Dict, Optional

from . import params

Buckets = Dict[str, float]


def weighted_amount(amounts_by_bucket: Buckets, factors: Dict[str, float]) -> float:
    """sum over buckets of balance x factor (missing buckets count as zero)."""
    unknown = set(amounts_by_bucket) - set(params.BUCKETS)
    if unknown:
        raise ValueError(f"unknown buckets: {sorted(unknown)}")
    total = 0.0
    for bucket, amount in amounts_by_bucket.items():
        if amount < 0:
            raise ValueError(f"negative amount in bucket {bucket}")
        total += amount * factors[bucket]
    return total


@dataclass(frozen=True)
class NsfrResult:
    asf: float
    rsf: float
    nsfr: float
    asf_by_category: Dict[str, float]
    rsf_by_category: Dict[str, float]


def compute_asf(
    items: Dict[str, Buckets],
    factors: Optional[Dict[str, Dict[str, float]]] = None,
    weighted_passthrough: Optional[Dict[str, float]] = None,
) -> Dict[str, float]:
    """ASF by category. Passthrough entries are disclosed weighted values with no balances."""
    factors = factors or params.ASF_FACTORS
    out = {cat: weighted_amount(b, factors[cat]) for cat, b in items.items()}
    for cat, w in (weighted_passthrough or {}).items():
        out[cat] = out.get(cat, 0.0) + w
    return out


def compute_rsf(
    items: Dict[str, Buckets],
    factors: Optional[Dict[str, Dict[str, float]]] = None,
    weighted_passthrough: Optional[Dict[str, float]] = None,
    off_balance_sheet_commitments: float = 0.0,
) -> Dict[str, float]:
    """RSF by category; off-balance-sheet commitments are charged at the OBS factor."""
    factors = factors or params.RSF_FACTORS
    out = {cat: weighted_amount(b, factors[cat]) for cat, b in items.items()}
    for cat, w in (weighted_passthrough or {}).items():
        out[cat] = out.get(cat, 0.0) + w
    if off_balance_sheet_commitments:
        obs = off_balance_sheet_commitments * params.OFF_BALANCE_SHEET_RSF.value
        out["off_balance_sheet"] = out.get("off_balance_sheet", 0.0) + obs
    return out


def compute_nsfr(
    asf_by_category: Dict[str, float], rsf_by_category: Dict[str, float]
) -> NsfrResult:
    asf = sum(asf_by_category.values())
    rsf = sum(rsf_by_category.values())
    if rsf <= 0:
        raise ValueError("RSF must be positive")
    return NsfrResult(asf, rsf, asf / rsf, dict(asf_by_category), dict(rsf_by_category))
