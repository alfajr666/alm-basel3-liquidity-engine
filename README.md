# alm-basel3-liquidity-engine

A tested Python engine for the Basel III liquidity ratios (LCR and NSFR) under Indonesian OJK rules, calibrated to Bank Mandiri's published Q3 2026 bank-only templates, with stress scenarios, a survival horizon and a contingency funding plan (CFP) ladder.

Project 3 of a four-repo ALM and treasury portfolio. Data cutoff 2026-11-30; bank disclosure position 2026-09-30.

![python](https://img.shields.io/badge/python-3.12%20%7C%203.13-blue)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/alfajr666/alm-basel3-liquidity-engine/blob/main/notebooks/lcr_nsfr_liquidity_engine.ipynb)

## What it does

| module | role |
|---|---|
| `alm_liquidity/params.py` | every regulatory parameter with citation (POJK 42/2015, POJK 50/2017, as amended by POJK 19/2024 and 20/2024; BCBS LCR30, NSF30) |
| `hqla.py` | haircuts, Level 1/2A/2B, the Basel 15% and 40% cap adjustments with unwind of secured funding |
| `lcr.py` | run-off and inflow lines, 75% inflow cap, ratio, statutory-range checks |
| `nsfr.py` | ASF and RSF factor matrices by category and maturity bucket |
| `calibration.py` | rebuilds the disclosed template and reports gaps |
| `stress.py` | four scenarios, survival horizon, CFP actions |
| `report.py`, `plots.py` | `outputs/summary.json` and Plotly figures |

## Run

```bash
pip install -r requirements.txt && pip install -e .
python scripts/build_processed.py   # optional: raw (IDR mn as printed) -> processed (IDR bn)
python scripts/run_pipeline.py      # processed data -> outputs/summary.json + outputs/figures/
pytest -q
jupyter nbconvert --to notebook --execute --inplace notebooks/lcr_nsfr_liquidity_engine.ipynb
```

## Data provenance

All bank figures come from Bank Mandiri's own Q3 2026 reports; regulatory parameters from OJK and BCBS texts. Row-level sources: `data/raw/SOURCES.md`. What could not be retrieved: `docs/DATA_GAPS.md`. Deviations and simplifications: `docs/DECISIONS.md`. Equations and parameter tables: `docs/METHODOLOGY.md`.

Stress shock sizes and the CFP repo are derived from sourced data by `scripts/derive_stress_calibration.py` (Mandiri's 30 Sep 2026 financial statements, BI PADG 22/2025 haircuts and PADG 23/2025 repo cap, the 2013 SBN sell-off, the 1998 run on BCA) and written with their provenance to `data/processed/stress_calibration.yaml`. The daily outflow profile, retail and facility run-off multipliers, loan-renewal cut and TD Valas size have no public source and are labelled design assumptions.

## Posts

`docs/post1_technical.md` (equations, code, limitations) and `docs/post2_executive.md` (fictional bank, ALCO story).

## License

MIT, Gilang Fajar Wijayanto.
