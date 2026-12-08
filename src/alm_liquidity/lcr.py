"""Liquidity Coverage Ratio: weighted flows, 75% inflow cap and the ratio.

LCR = stock of HQLA / total net cash outflows over the next 30 calendar days, where
net outflows = outflows - min(inflows, 75% x outflows)   (POJK 42/2015 Pasal 2(2), 41(3)).
Amounts are IDR bn; rates are decimals.
"""

from dataclasses import dataclass
from typing import Optional, Sequence

from . import params


@dataclass(frozen=True)
class FlowLine:
    """One template line: balance (unweighted) times run-off / inflow rate."""

    code: str
    label: str
    category: str
    unweighted_idr_bn: float
    rate_dec: float

    @property
    def weighted_idr_bn(self) -> float:
        return self.unweighted_idr_bn * self.rate_dec


@dataclass(frozen=True)
class LcrResult:
    hqla_total_post_cap: float
    outflows: float
    inflows: float
    inflows_capped: float
    net_outflows: float
    lcr: float
    inflow_cap_binding: bool


def total_weighted(lines: Sequence[FlowLine]) -> float:
    return sum(line.weighted_idr_bn for line in lines)


def cap_inflows(
    inflows_idr_bn: float,
    outflows_idr_bn: float,
    cap_share: float = params.INFLOW_CAP_SHARE.value,
) -> float:
    """Inflows counted in the LCR: at most cap_share (75%) of total outflows."""
    if inflows_idr_bn < 0 or outflows_idr_bn < 0:
        raise ValueError("flows must be non-negative")
    return min(inflows_idr_bn, cap_share * outflows_idr_bn)


def compute_lcr(
    hqla_total_post_cap: float,
    outflow_lines: Sequence[FlowLine],
    inflow_lines: Sequence[FlowLine],
) -> LcrResult:
    """LCR from a set of weighted flow lines and a post-cap HQLA stock."""
    return compute_lcr_from_totals(
        hqla_total_post_cap, total_weighted(outflow_lines), total_weighted(inflow_lines)
    )


def compute_lcr_from_totals(
    hqla_total_post_cap: float, outflows: float, inflows: float
) -> LcrResult:
    capped = cap_inflows(inflows, outflows)
    net = outflows - capped
    if net <= 0:
        raise ValueError("net cash outflows must be positive (outflows are > 0 by the 75% cap)")
    return LcrResult(
        hqla_total_post_cap=hqla_total_post_cap,
        outflows=outflows,
        inflows=inflows,
        inflows_capped=capped,
        net_outflows=net,
        lcr=hqla_total_post_cap / net,
        inflow_cap_binding=inflows > capped,
    )


def implied_rate(unweighted: float, weighted: float) -> Optional[float]:
    """Disclosed weighted / unweighted, or None for an empty line."""
    if unweighted == 0:
        return None
    return weighted / unweighted


def statutory_range(category: str, kind: str) -> tuple:
    """(min, max) statutory rate of a template category; kind is 'outflow' or 'inflow'."""
    table = params.RUNOFF if kind == "outflow" else params.INFLOW
    lo, hi, _ = table[category]
    return lo, hi


def rate_within_statutory(category: str, rate: float, kind: str, tol: float = 1e-6) -> bool:
    lo, hi = statutory_range(category, kind)
    return lo - tol <= rate <= hi + tol


def lcr_envelope(
    hqla_total_post_cap: float,
    outflow_unweighted: dict,
    inflow_unweighted: dict,
) -> tuple:
    """LCR bounds from statutory rate ranges: (lowest, highest) achievable LCR.

    Lowest LCR: every outflow at its maximum rate, every inflow at its minimum rate.
    Highest LCR: the reverse. A disclosed LCR must fall between them.
    """
    out_hi = sum(v * statutory_range(c, "outflow")[1] for c, v in outflow_unweighted.items())
    out_lo = sum(v * statutory_range(c, "outflow")[0] for c, v in outflow_unweighted.items())
    in_hi = sum(v * statutory_range(c, "inflow")[1] for c, v in inflow_unweighted.items())
    in_lo = sum(v * statutory_range(c, "inflow")[0] for c, v in inflow_unweighted.items())
    lowest = compute_lcr_from_totals(hqla_total_post_cap, out_hi, in_lo).lcr
    highest = compute_lcr_from_totals(hqla_total_post_cap, out_lo, in_hi).lcr
    return lowest, highest
