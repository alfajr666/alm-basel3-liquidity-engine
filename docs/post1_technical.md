---
title: "Rebuilding a bank's LCR and NSFR from the regulation: an engine calibrated to Bank Mandiri's Q3 2026 disclosure"
description: "A tested Python engine for the Basel III liquidity ratios under OJK rules, reconciled line by line to a published Q3 2026 template, with stress scenarios, a survival horizon and a contingency funding ladder."
pubDate: 2026-12-09
author: "Fajaranz"
tags: ["alm", "treasury", "liquidity", "lcr", "nsfr", "basel", "python"]
image:
  url: "/api/images/basel3-liquidity-engine.png"
  alt: "LCR bridge chart: weighted outflows, counted inflows, net outflows and the HQLA stock"
---

A liquidity ratio is easy to read and hard to reproduce. A bank publishes one number, the Liquidity Coverage Ratio (LCR) or the Net Stable Funding Ratio (NSFR), and a template of weighted balances behind it. Whether you can rebuild that number from the regulation and the unweighted balances is a good test of whether you understand the mechanics: the High-Quality Liquid Asset (HQLA) caps, the run-off and inflow rates, the 75% inflow cap, and the Available and Required Stable Funding (ASF and RSF) factor matrices.

This post describes `alm_liquidity`, a small engine that does that for Indonesian commercial banks, and what happened when I calibrated it to Bank Mandiri's published Q3 2026 bank-only templates. Code, data and the executed notebook are in the [repository](https://github.com/alfajr666/alm-basel3-liquidity-engine); the notebook opens in [Colab](https://colab.research.google.com/github/alfajr666/alm-basel3-liquidity-engine/blob/main/notebooks/lcr_nsfr_liquidity_engine.ipynb) without credentials.

The headline result: the engine returns an LCR of 125.77% against 125.77% disclosed, and an NSFR of 108.82% against 108.82% disclosed. How much of that agreement is evidence and how much is construction is the more interesting question, and I come back to it below.

## The regulatory frame

The base rules are POJK 42/POJK.03/2015 for the LCR and POJK 50/POJK.03/2017 for the NSFR. POJK 19/2024 and POJK 20/2024, both signed on 1 November 2024, amend them. Reading the amending text, the changes are about scope and wording rather than parameters: the ratios now apply to all conventional commercial banks including KBMI 1 banks, KBMI 1 banks move to daily LCR calculation and monthly and quarterly reporting from the December 2024 position, the HQLA definition and the criteria for pledged retail deposits are reworded, an Internal Liquidity Adequacy Assessment Process (ILAAP) gets a regulatory basis, and for the NSFR only stage 2 and stage 3 loan-loss allowances (CKPN) are deducted from carrying values. The run-off rates, inflow rates and stable-funding factors are those of the base regulations, so that is where the engine's parameters cite.

Every parameter sits in one module, `params.py`, with a regulation, article and URL. A test fails if a parameter lacks a citation. For example, stable retail deposits run off at 5% (Pasal 17(2)), less stable at 10% (Pasal 18(2)), derivatives at 100% (Pasal 28(5)), and the minimum ratio is 100% (Pasal 2(4)).

## HQLA and the composition caps

HQLA is not simply the sum of liquid assets. Level 2 assets can be at most 40% of the stock and Level 2B at most 15%, tested after haircuts. The Basel formulation (BCBS LCR30.34 to 30.39) is:

$$\text{HQLA} = L_1 + L_{2A} + L_{2B} - \text{Adj}_{15} - \text{Adj}_{40}$$

$$\text{Adj}_{15} = \max\left(\tilde L_{2B} - \tfrac{15}{85}(\tilde L_1 + \tilde L_{2A}),\; \tilde L_{2B} - \tfrac{15}{60}\tilde L_1,\; 0\right)$$

$$\text{Adj}_{40} = \max\left(\tilde L_{2A} + \tilde L_{2B} - \text{Adj}_{15} - \tfrac{2}{3}\tilde L_1,\; 0\right)$$

The tilde marks the adjusted amounts: post-haircut holdings after unwinding any secured funding, secured lending or collateral swap that matures inside 30 days. The caps are tested on the adjusted amounts and applied to the actual holdings. The implementation is a direct transcription:

```python
adj15 = max(
    adj_l2b - l2b_cap / (1.0 - l2b_cap) * (adj_l1 + adj_l2a),
    adj_l2b - l2b_cap / (1.0 - l2_cap) * adj_l1,
    0.0,
)
adj40 = max(adj_l2a + adj_l2b - adj15 - l2_cap / (1.0 - l2_cap) * adj_l1, 0.0)
```

The ratios 15/85 and 2/3 come straight from LCR30.35 and LCR30.36. The closed-form `max()` expressions are LCR30.38 and LCR30.39, which the BIS publishes as images, so I could not quote them as text; the code derives them from the two stated ratios and the tests pin the result. The tests cover hand-computed cases for no cap, the Level 2B cap alone, the Level 2 cap alone and both together, an unwind case where returning Level 1 collateral relaxes the cap, and an invariant check on 500 seeded random portfolios that Level 2 stays at or below 40% and Level 2B at or below 15% of the post-cap stock.

Bank Mandiri's disclosure does not split HQLA by level. It publishes total HQLA of IDR 364,113 bn (bank-only) and says, for the consolidated group, that government securities are 44.13% and placements at Bank Indonesia 33.30% of HQLA. Both are Level 1 under Pasal 10. The remaining 22.57% is described only as cash and other. The base case therefore treats disclosed HQLA as Level 1 and the cap does not bind. To show the mechanism on real scale, the notebook runs a hypothetical: if the residual 22.57% were Level 2B instead, the 15% cap would remove IDR 32,427 bn, HQLA would fall to IDR 331,686 bn, and the LCR would be 114.57%. That is a sensitivity, not a disclosed fact.

## The LCR

The LCR is HQLA over net cash outflows, where net outflows are outflows less inflows capped at 75% of outflows:

$$\text{LCR} = \frac{\text{HQLA}}{\text{Outflows} - \min(\text{Inflows},\ 0.75\,\text{Outflows})}$$

For Mandiri's bank-only Q3 2026 template, weighted outflows are IDR 588,245 bn and weighted inflows IDR 298,746 bn. The inflow cap is not binding: counted inflows are 298,746 against a cap of 441,184. Net outflows are IDR 289,499 bn, which gives 125.77%.

The calibration works line by line. Each template row is an unweighted balance and a weighted value. Where the regulation prescribes a single rate, the disclosed weighted value should equal balance times that rate. It does: stable retail at 5.00%, less stable retail at 10.00%, the bank's own unsecured debt at 100%, derivative outflows at 100% and other contractual outflows at 100%. Those lines are 51.3% of weighted outflows, and they are reproduced from the regulation alone.

The other lines mix statutory rates and the template does not disclose the mix. Operational deposits carry 5% if insured and 25% if not; the disclosed weighted-to-unweighted ratio is 23.8%. Non-operational corporate funding spans 20% to 100% depending on counterparty and insurance; the ratio is 50.4%. Undrawn facilities, contingent funding and performing-loan inflows work the same way. For these lines the engine uses the disclosed ratio and checks that it lies inside the statutory range. All of them do.

That is the honest accounting of the 0.003 percentage point gap to the disclosed ratio (it is rounding of the printed 125.77%). The match on mixed lines is partly by construction. The independent evidence is the single-rate lines and the range checks. A cruder test, the envelope you get by putting every mixed line at its statutory extreme, brackets the ratio between 51.2% and 381.9%: correct, and nearly useless, which is the point. The template withholds exactly the information that would narrow it.

## The NSFR

The NSFR divides available by required stable funding. Each is a sum of carrying value by maturity bucket (no maturity, under six months, six to twelve months, one year or more) times a factor by category:

$$\text{NSFR} = \frac{\sum_c \sum_b A_{c,b}\, f^{ASF}_{c,b}}{\sum_c \sum_b A_{c,b}\, f^{RSF}_{c,b}}$$

Here the calibration is sharper, because the disclosure gives unweighted balances by bucket and the weighted result per row. Applying the factors (95% for stable retail, 90% for less stable, 50% for operational deposits, 100% for capital, 50% and 85% for loans below and above one year, 65% for low-risk-weight loans of one year or more, 100% for derivative assets) reproduces the bank's weighted value row by row to within IDR 0.01 bn for capital, both retail rows, operational deposits, deposits at other banks, loans to financial institutions, all non-financial loan and mortgage rows, performing securities and derivative assets. That is an independent check on the factor table, which matters because the final annex of POJK 50/2017 was not extractable and I used the Basel text and the OJK draft annex.

One row does not reproduce: other corporate funding. It mixes funding from non-financial corporates (50% ASF under one year) with funding from financial institutions and central banks (0% under six months), and the template does not split the balance. Rebuilt naively, the model NSFR would be 113.81%, which is 4.99 percentage points above the disclosed 108.82%. I back-solved the amount of under-six-month funding at 0% that reconciles the row, IDR 141,116 bn, and flagged it as derived in the data. It is a derived number, not a disclosed one. With it the model gives ASF of IDR 1,541,493 bn, RSF of IDR 1,416,502 bn and an NSFR of 108.82%. About 88.4% of RSF is rebuilt from factors; the rest (HQLA for the NSFR, other assets, gross derivative liabilities and off-balance-sheet items) is disclosed only as weighted values and passed through.

## Stress scenarios and survival horizon

The engine stresses the calibrated book in four scenarios. Shock sizes are derived from public data by `stress_calibration.py` and written to `data/processed/stress_calibration.yaml` with their provenance. Mandiri does not publish top-20 depositor concentration, but its September 2026 consolidated statements do disclose related-party deposits from government bodies and state-owned enterprises: IDR 386,496 bn, 21.4% of customer deposits, or 42.8% of the bank-only corporate deposit pool in the LCR template. Scenario B withdraws 35% of that block inside 30 days. The 35% is the share of deposits BCA lost in the run of May 1998, by its president director's account, the only Indonesian bank-level run with a published number.

| scenario | LCR | NSFR | survival (days) |
|---|---|---|---|
| A. Regulatory baseline | 125.77% | 108.82% | 37.7 |
| B. Government and SOE deposits, 35% withdrawn | 94.88% | 104.05% | 17.5 |
| C. 2013-size SBN sell-off, higher retail run-off | 108.05% | 106.42% | 32.4 |
| D. Combined | 83.94% | 101.64% | 11.0 |

Scenario C repeats the 2013 taper tantrum, when SBN yields rose 145 to 250 bp across the curve between end-May and end-July (Asian Development Bank). It takes the low end, 145 bp. Mandiri's statements split its rupiah government bonds by remaining maturity (IDR 22.2 tn under one year, 90.6 tn one to five, 67.7 tn five to ten, 22.7 tn beyond); the balance-weighted modified duration of a par bond at each bucket's representative tenor on the 30 November IGSYC is 4.09, so the price loss is 5.9%, applied to the 44.13% SBN share of HQLA. The scenario also doubles retail run-off rates and raises facility drawdown by half; those two multipliers have no public source and are labelled design assumptions. NSFR moves only through ASF in the model.

Survival horizon is the number of days until cumulative net outflow exceeds the HQLA stock. The LCR only says whether the 30-day total is covered; the horizon depends on timing. The engine spreads the 30-day net outflow over days with a geometric profile, $p_d \propto \rho^{d-1}$, with $\rho$ lower (faster decay, more front-loading) for the depositor scenarios. After day 30 outflows continue at the 30-day average rate.

```python
path = cumulative_outflow_path(net_outflow_30d, rho, horizon_days, cap_days)
over = np.nonzero(path > hqla)[0]
if over.size == 0:
    return float(cap_days)
d = int(over[0])
prev = path[d - 1] if d > 0 else 0.0
return float(d + (hqla - prev) / (path[d] - prev))
```

The baseline lasts 37.7 days. Scenario B alone takes the LCR below 100% and exhausts HQLA in 17.5 days because the withdrawals arrive early. The combined scenario falls to 83.94% and exhausts HQLA in 11.0 days. The profile is a modelling choice, not a regulatory parameter, and the survival numbers should be read as relative.

## Contingency funding actions

On the combined scenario the engine applies three actions, each alone and then cumulatively. The repo is sized by rule: PADG 23/2025 Pasal 48(3) lets a bank use the securities in its macroprudential liquidity buffer for repo with Bank Indonesia up to 4% of rupiah deposits, IDR 55,977 bn for Mandiri. Its haircut is Bank Indonesia's schedule for monetary operations in PADG 22/2025 (SUN: 2% under one year, 5% for one to five years, 7.5% beyond), weighted by Mandiri's maturity profile: 5.8%. The renewal cut (20% of the rolled-over share) and the TD Valas size are design assumptions.

| action | standalone LCR effect | standalone NSFR effect |
|---|---|---|
| Repo of SBN with Bank Indonesia (PLM cap) | -0.75 pp | 0.00 pp |
| Stop rolling over a share of maturing performing loans | +1.05 pp | +0.19 pp |
| TD Valas mobilisation (IDR 30,000 bn equivalent) | +7.10 pp | +1.06 pp |

The repo result is the instructive one. In Indonesia government securities are Level 1, so repoing them swaps Level 1 securities for Level 1 cash less the repo haircut. The LCR falls slightly: the action raises IDR 51,360 bn of cash and costs IDR 3,154 bn of HQLA. Its value is liquidity without a sale into a stressed market, which the ratio does not reward. Stopping loan roll-overs raises counted inflows by IDR 5,241 bn and lowers RSF by IDR 2,620 bn. TD Valas adds IDR 30,000 bn of HQLA and IDR 15,000 bn of ASF. The TD Valas inflow is foreign-currency HQLA against mostly Rupiah outflows, so it flatters the all-currency LCR and currency-specific monitoring should be watched; the engine does not model currencies separately. Below 100% in stress, Basel allows HQLA to be used (LCR20.5) and POJK 42/2015 Pasal 3 requires notifying OJK and an action plan, with OJK approval for using HQLA below the minimum; I read that article through a summarising tool and did not confirm the 2024 amendments' effect on it. Together they lift the combined-scenario LCR from 83.94% to 91.43% and the NSFR from 101.64% to 102.89%, leaving an HQLA shortfall to 100% of IDR 35,759 bn, down from IDR 67,846 bn.

## Limitations

- **HQLA levels are not disclosed.** The base case treats all HQLA as Level 1. The cap mechanism is verified by tests and a hypothetical sensitivity, not by a disclosed split.
- **Mixed template lines are calibrated, not derived.** Operational and non-operational deposits, facilities, contingent funding and performing-loan inflows use disclosed weighted-to-unweighted ratios. One NSFR line is back-solved.
- **Some stress inputs have no public source.** The concentrated-withdrawal block is related-party deposits on a consolidated basis set against a bank-only template, and the run rate comes from one historical run. The daily outflow profile, retail and facility multipliers, renewal cut and TD Valas size are design assumptions. The haircut schedule is the one in force when PADG 22/2025 was enacted (October 2025); BI publishes later changes on its settlement system, which I could not access.
- **NSFR in stress moves through ASF only.** HQLA used is not removed from RSF.
- **One bank, bank-only basis.** BRI's Q3 2026 template could not be retrieved, so there is no second-bank calibration. Consolidated Mandiri ratios (LCR 127.40%, NSFR 108.39%) serve as a cross-check only.
- **Regulation text was read through a summarising fetch tool**, and the NSFR factor annex is the OJK draft. The factors that matter for this book are verified against the bank's own weighted columns, but article references should be checked against the PDFs before external use.

## Data

All bank figures are from PT Bank Mandiri (Persero) Tbk's published Q3 2026 reports, position 30 September 2026, retrieved 8 December 2026: the [LCR report](https://www.bankmandiri.co.id/en/web/ir/liquidity-coverage-ratio-lcr-), the [NSFR report](https://www.bankmandiri.co.id/en/web/ir/net-stable-funding-ratio-nsfr-) and the Q3 2026 publication for balance-sheet totals (total assets IDR 2,588,298 bn bank-only). Regulatory parameters come from [POJK 42/2015](https://peraturan.go.id/files/ojk42-2015bt.pdf), [POJK 50/2017](https://peraturan.go.id/files/ojk50-2017bt.pdf), [POJK 19/2024](https://peraturan.go.id/filespengundangan/peraturan-ojk-no-19-tahun-2024.pdf), [POJK 20/2024](https://peraturan.go.id/filespengundangan/peraturan-ojk-no-20-tahun-2024.pdf) and the BCBS Basel Framework chapters [LCR30](https://www.bis.org/basel_framework/chapter/LCR/30.htm) and [NSFR30](https://www.bis.org/basel_framework/chapter/NSF/30.htm). Every row, URL and location is in `data/raw/SOURCES.md`; what was not retrievable is in `docs/DATA_GAPS.md`. The PDFs themselves could not be downloaded in the build environment, so every subtotal of the transcribed tables is re-added in the test suite.

The engine is the first of several pieces; the next step is to feed its `summary.json` into an ALCO reporting pack.
