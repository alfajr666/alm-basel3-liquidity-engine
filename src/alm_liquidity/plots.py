"""Plotly figures (pure builders; saving is done by the caller)."""

from typing import Dict, List

import plotly.graph_objects as go

PALETTE = {
    "blue": "#2a6f97",
    "teal": "#2a9d8f",
    "amber": "#e9a23b",
    "red": "#c0392b",
    "grey": "#8d99ae",
    "navy": "#1d3557",
}
_LAYOUT = dict(
    template="plotly_white",
    font=dict(family="Helvetica, Arial, sans-serif", size=13),
    margin=dict(l=70, r=30, t=70, b=60),
)


def fig_hqla_composition(
    hqla_idr_bn: float, gov_share: float, bi_share: float, residual_share: float
) -> go.Figure:
    labels = [
        "Government securities (SBN)",
        "Placements at Bank Indonesia",
        "Residual (cash, other)",
    ]
    shares = [gov_share, bi_share, residual_share]
    colors = [PALETTE["blue"], PALETTE["teal"], PALETTE["grey"]]
    fig = go.Figure()
    for lab, sh, col in zip(labels, shares, colors):
        fig.add_bar(
            x=[sh * hqla_idr_bn / 1000.0],
            y=["HQLA"],
            orientation="h",
            name=lab,
            marker_color=col,
            text=[f"{sh * 100:.1f}%"],
            textposition="inside",
        )
    fig.update_layout(
        barmode="stack",
        title="HQLA composition, Bank Mandiri Q3 2026 (shares as published; levels not split)",
        xaxis_title="IDR trillion (bank-only HQLA, composition shares from consolidated report)",
        height=300,
        **_LAYOUT,
    )
    return fig


def fig_lcr_waterfall(hqla: float, outflows: float, inflows_capped: float, lcr: float) -> go.Figure:
    net = outflows - inflows_capped
    fig = go.Figure(
        go.Waterfall(
            x=["Weighted outflows", "Counted inflows", "Net outflows", "HQLA stock"],
            measure=["absolute", "relative", "total", "absolute"],
            y=[outflows / 1000, -inflows_capped / 1000, 0, hqla / 1000],
            connector={"line": {"color": PALETTE["grey"]}},
            increasing={"marker": {"color": PALETTE["teal"]}},
            decreasing={"marker": {"color": PALETTE["teal"]}},
            totals={"marker": {"color": PALETTE["red"]}},
            text=[
                f"{outflows / 1000:,.0f}",
                f"-{inflows_capped / 1000:,.0f}",
                f"{net / 1000:,.0f}",
                f"{hqla / 1000:,.0f}",
            ],
            textposition="outside",
        )
    )
    fig.add_annotation(
        x=3,
        y=hqla / 1000,
        text=f"LCR = HQLA / net outflows = {lcr * 100:.2f}%",
        showarrow=False,
        yshift=40,
    )
    fig.update_layout(
        title="LCR bridge: 30-day weighted outflows less counted inflows, against HQLA",
        yaxis_title="IDR trillion",
        height=450,
        showlegend=False,
        **_LAYOUT,
    )
    return fig


def fig_nsfr_bars(asf: Dict[str, float], rsf: Dict[str, float], nsfr: float) -> go.Figure:
    fig = go.Figure()
    for i, (k, v) in enumerate(sorted(asf.items(), key=lambda kv: -kv[1])):
        if v > 0:
            fig.add_bar(x=["ASF"], y=[v / 1000], name=k, marker_color=_tint(PALETTE["teal"], i))
    for i, (k, v) in enumerate(sorted(rsf.items(), key=lambda kv: -kv[1])):
        if v > 0:
            fig.add_bar(x=["RSF"], y=[v / 1000], name=k, marker_color=_tint(PALETTE["blue"], i))
    fig.update_layout(
        barmode="stack",
        title=f"NSFR: available vs required stable funding (NSFR {nsfr * 100:.2f}%)",
        yaxis_title="IDR trillion (weighted)",
        height=550,
        legend=dict(font=dict(size=10)),
        **_LAYOUT,
    )
    return fig


def _tint(hex_color: str, i: int) -> str:
    """Lighten a base colour by index so stacked segments stay distinguishable."""
    r, g, b = (int(hex_color[j : j + 2], 16) for j in (1, 3, 5))
    f = min(0.12 * i, 0.75)
    return "#%02x%02x%02x" % tuple(int(c + (255 - c) * f) for c in (r, g, b))


def fig_survival(
    scenarios: List[dict], hqla_by_scenario: Dict[str, float], days: int = 60
) -> go.Figure:
    fig = go.Figure()
    colors = [PALETTE["navy"], PALETTE["amber"], PALETTE["blue"], PALETTE["red"]]
    for sc, col in zip(scenarios, colors):
        path = sc["cumulative_outflow_path"][:days]
        fig.add_scatter(
            x=list(range(1, len(path) + 1)),
            y=[p / 1000 for p in path],
            name=sc["name"],
            line=dict(color=col, width=2),
        )
        fig.add_hline(
            y=hqla_by_scenario[sc["name"]] / 1000,
            line=dict(color=col, dash="dot", width=1),
        )
    fig.add_vline(x=30, line=dict(color=PALETTE["grey"], dash="dash"), annotation_text="30 days")
    fig.update_layout(
        title="Survival horizon: cumulative net outflow (solid) vs HQLA stock (dotted)",
        xaxis_title="Days",
        yaxis_title="IDR trillion",
        height=560,
        legend=dict(orientation="h", y=-0.2),
        **_LAYOUT,
    )
    return fig


def fig_cfp_ladder(ladder: dict) -> go.Figure:
    labels = ["Pre-action"] + [a["action"] for a in ladder["actions"]]
    lcr = [ladder["pre_action_lcr"] * 100] + [a["cumulative_lcr"] * 100 for a in ladder["actions"]]
    fig = go.Figure(
        go.Bar(x=labels, y=lcr, marker_color=PALETTE["blue"], text=[f"{v:.1f}%" for v in lcr])
    )
    fig.add_hline(
        y=100, line=dict(color=PALETTE["red"], dash="dash"), annotation_text="100% minimum"
    )
    fig.update_layout(
        title=f"CFP action ladder, cumulative LCR ({ladder['scenario']})",
        yaxis_title="LCR (%)",
        yaxis_range=[min(lcr) - 10, max(lcr) + 8],
        height=450,
        **_LAYOUT,
    )
    return fig
