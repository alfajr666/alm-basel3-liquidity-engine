"""Assemble outputs/summary.json and figures from the processed data."""

import datetime as dt
import json
from pathlib import Path

import yaml

from . import calibration as cal
from . import data as data_mod
from . import params, plots, stress
from .schemas import BankDataset, StressAssumptions

AS_OF = "2026-11-30"
DATA_GAPS = [
    "BRI (BBRI) Q3 2026 LCR/NSFR template not retrievable; calibration uses Bank Mandiri only.",
    "Bank Mandiri top-20 depositor concentration not disclosed; the concentrated-withdrawal"
    " scenario uses disclosed related-party (government/SOE) deposits instead.",
    "Disclosed HQLA is not split by Level 1/2A/2B; engine treats it as Level 1 (see DECISIONS).",
    "Final Lampiran I of POJK 42/2015 (cap formula) and POJK 50/2017 (factor tables) not"
    " extractable; BCBS text and OJK draft annex used, factors verified against Mandiri's"
    " weighted columns.",
    "Daily outflow profile, retail/facility run-off multipliers, loan-renewal cut and TD Valas"
    " size have no public source and remain labelled design assumptions.",
]


def load_inputs(root: Path) -> tuple:
    root = Path(root)
    ds = data_mod.load_dataset(root / "data/processed/mandiri_2026q3_bank_only.json")
    assumptions = StressAssumptions.model_validate(
        yaml.safe_load((root / "data/processed/stress_calibration.yaml").read_text())
    )
    return ds, assumptions


def build_summary(ds: BankDataset, assumptions: StressAssumptions) -> dict:
    lcr_cal = cal.calibrate_lcr(ds)
    res, stock = lcr_cal["result"], lcr_cal["stock"]
    nsfr_cal = cal.calibrate_nsfr(ds)
    nsfr_naive = cal.calibrate_nsfr(ds, back_solve=False)
    nres = nsfr_cal["result"]
    scenarios = [stress.scenario_result(ds, sp, assumptions) for sp in assumptions.scenarios]
    ladders = {sp.name: stress.cfp_ladder(ds, assumptions, sp) for sp in assumptions.scenarios}
    single_rate = [
        r for r in lcr_cal["rates"] if r["kind"] == "outflow" and r["single_statutory_rate"]
    ]
    indep_w = sum(r["weighted_idr_bn"] for r in single_rate)
    sens = {lvl: cal.hqla_residual_sensitivity(ds, lvl) for lvl in ("L2A", "L2B")}
    return {
        "project": "alm-basel3-liquidity-engine",
        "as_of": AS_OF,
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "units": {"idr": "IDR bn", "usd": "USD mn", "rates": "decimal"},
        "data_gaps": DATA_GAPS,
        "bank": {
            "name": ds.bank,
            "basis": ds.basis,
            "disclosure_position_date": ds.as_of,
            "note": "Calibrates the book to the bank's own Q3 2026 LCR/NSFR disclosure.",
        },
        "lcr": {
            "hqla_l1": stock.level1,
            "hqla_l2a": stock.level2a,
            "hqla_l2b": stock.level2b,
            "hqla_total_post_cap": stock.total_post_cap,
            "outflows": res.outflows,
            "inflows": res.inflows,
            "inflows_capped": res.inflows_capped,
            "inflow_cap_idr_bn": params.INFLOW_CAP_SHARE.value * res.outflows,
            "net_outflows": res.net_outflows,
            "lcr": res.lcr,
            "inflow_cap_binding": res.inflow_cap_binding,
            "hqla_basis": "Disclosed total HQLA treated as Level 1; the disclosure does not split"
            " Level 2A/2B (assumption, see docs/DECISIONS.md).",
        },
        "nsfr": {
            "asf": nres.asf,
            "rsf": nres.rsf,
            "nsfr": nres.nsfr,
            "asf_by_category": nres.asf_by_category,
            "rsf_by_category": nres.rsf_by_category,
        },
        "stress_scenarios": [
            {
                "name": s["name"],
                "lcr": s["lcr"],
                "nsfr": s["nsfr"],
                "survival_days": s["survival_days"],
                "hqla_used": s["hqla_used"],
                "hqla_post_shock": s["hqla_post_shock"],
                "net_outflows": s["net_outflows"],
                "details": s["details"],
            }
            for s in scenarios
        ],
        "cfp_actions": ladders,
        "reported_vs_model": {
            "lcr": {
                "model": res.lcr,
                "disclosed": ds.lcr.disclosed_lcr_dec,
                "difference_pp": lcr_cal["difference_pp"],
            },
            "nsfr": {
                "model": nres.nsfr,
                "disclosed": ds.nsfr.disclosed_nsfr_dec,
                "difference_pp": nsfr_cal["difference_pp"],
            },
            "consolidated_disclosed": {
                "lcr": ds.consolidated_check["lcr_dec"],
                "nsfr": ds.consolidated_check["nsfr_dec"],
            },
        },
        "calibration": {
            "lcr_envelope_lowest": lcr_cal["envelope_lowest"],
            "lcr_envelope_highest": lcr_cal["envelope_highest"],
            "share_of_weighted_outflows_independently_reproduced": indep_w / res.outflows,
            "rate_check": [
                {
                    k: r[k]
                    for k in (
                        "code",
                        "implied_rate_dec",
                        "statutory_min",
                        "statutory_max",
                        "inside_statutory_range",
                    )
                }
                for r in lcr_cal["rates"]
            ],
            "nsfr_rsf_share_rebuilt_from_factors": nsfr_cal["rsf_rebuilt_share"],
            "nsfr_without_fi_cb_back_solve": nsfr_naive["result"].nsfr,
            "derived_fi_cb_funding_lt_6m": ds.nsfr.derived_fi_cb_funding_lt_6m_idr_bn,
            "hqla_residual_sensitivity": {
                lvl: {
                    "hqla_total_post_cap": st.total_post_cap,
                    "adjustment_15pct_cap": st.adjustment_15pct_cap,
                    "adjustment_40pct_cap": st.adjustment_40pct_cap,
                    "lcr": st.total_post_cap / res.net_outflows,
                }
                for lvl, st in sens.items()
            },
            "hqla_composition_consolidated": ds.hqla_composition_consolidated.model_dump(),
            "balance_sheet": {
                "total_assets": ds.balance_sheet.total_assets_idr_bn,
                "deposits_total": ds.balance_sheet.deposits_total_idr_bn,
            },
        },
        "stress_calibration": {
            "banner": assumptions.banner,
            "file": "data/processed/stress_calibration.yaml",
            "scenarios": [s.model_dump() for s in assumptions.scenarios],
            "cfp": assumptions.cfp.model_dump(),
        },
        "_scenario_paths": {s["name"]: s["cumulative_outflow_path"] for s in scenarios},
    }


def write_figures(summary: dict, ds: BankDataset, out_dir: Path) -> list:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    comp = ds.hqla_composition_consolidated
    lcr = summary["lcr"]
    scen = [
        {
            "name": s["name"],
            "cumulative_outflow_path": summary["_scenario_paths"][s["name"]],
        }
        for s in summary["stress_scenarios"]
    ]
    figs = {
        "hqla_composition": plots.fig_hqla_composition(
            lcr["hqla_total_post_cap"],
            comp.government_securities_share_dec,
            comp.bi_placements_share_dec,
            comp.residual_share_dec,
        ),
        "lcr_waterfall": plots.fig_lcr_waterfall(
            lcr["hqla_total_post_cap"], lcr["outflows"], lcr["inflows_capped"], lcr["lcr"]
        ),
        "nsfr_asf_rsf": plots.fig_nsfr_bars(
            summary["nsfr"]["asf_by_category"],
            summary["nsfr"]["rsf_by_category"],
            summary["nsfr"]["nsfr"],
        ),
        "stress_survival": plots.fig_survival(
            scen, {s["name"]: s["hqla_post_shock"] for s in summary["stress_scenarios"]}
        ),
        "cfp_ladder": plots.fig_cfp_ladder(list(summary["cfp_actions"].values())[-1]),
    }
    written = []
    for name, fig in figs.items():
        path = out_dir / f"{name}.html"
        fig.write_html(str(path), include_plotlyjs="cdn")
        written.append(str(path))
        try:
            fig.write_image(str(out_dir / f"{name}.png"), scale=2)
            written.append(str(out_dir / f"{name}.png"))
        except Exception:  # kaleido/chrome unavailable: HTML is the contract
            pass
    return written


def run_pipeline(root: Path) -> dict:
    root = Path(root)
    ds, assumptions = load_inputs(root)
    summary = build_summary(ds, assumptions)
    write_figures(summary, ds, root / "outputs/figures")
    out = {k: v for k, v in summary.items() if not k.startswith("_")}
    (root / "outputs").mkdir(exist_ok=True)
    (root / "outputs/summary.json").write_text(json.dumps(out, indent=2) + "\n")
    return out
