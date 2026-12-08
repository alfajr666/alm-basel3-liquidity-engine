# Methodology

Units: IDR billion (IDR bn) for all amounts; rates and ratios are decimals; the disclosure units (IDR million) are converted by dividing by 1,000. No foreign-currency conversion is needed: the TD Valas action is sized directly as an IDR-equivalent amount, so no JISDOR rate is used. LCR and NSFR are stock and 30-day flow measures, so no day-count convention applies.

Sources: `data/raw/SOURCES.md`. Parameters: `src/alm_liquidity/params.py` (each with a citation and URL).

## 1. HQLA and the composition caps

Level 1 (cash, Bank Indonesia placements, 0% risk-weight sovereign and central-bank securities, including Rupiah SBN) carries no haircut (POJK 42/2015 Pasal 10(2); POJK 19/2024 Pasal 10). Level 2A carries a 15% haircut (Pasal 11(2)). Level 2B carries 25% (qualifying RMBS) or 50% (corporate debt, non-bank subsidiary equities, other) (Pasal 12(2); POJK 19/2024 Pasal 12(2)).

Let $L_1, L_{2A}, L_{2B}$ be post-haircut holdings and $\tilde L_1, \tilde L_{2A}, \tilde L_{2B}$ the *adjusted* amounts (post-haircut, after unwinding secured funding, secured lending and collateral swaps that mature within 30 days). The caps are tested on the adjusted amounts and applied to the holdings (BCBS LCR30.34-30.37; POJK 42/2015 Pasal 7(3)-(5)):

$$\text{Adj}_{15} = \max\left(\tilde L_{2B} - \tfrac{15}{85}(\tilde L_1 + \tilde L_{2A}),\; \tilde L_{2B} - \tfrac{15}{60}\tilde L_1,\; 0\right)$$

$$\text{Adj}_{40} = \max\left(\tilde L_{2A} + \tilde L_{2B} - \text{Adj}_{15} - \tfrac{2}{3}\tilde L_1,\; 0\right)$$

$$\text{HQLA} = L_1 + L_{2A} + L_{2B} - \text{Adj}_{15} - \text{Adj}_{40}$$

The ratios 15/85 and 2/3 are stated in LCR30.35-30.36. The closed-form `max()` expressions are LCR30.38-30.39, which are images on the BIS page; the code encodes them from 30.35-30.36 and the tests check the result against hand computation (including the case where Level 2B exceeds 15%) and the invariants Level 2 <= 40% and Level 2B <= 15% of the post-cap stock on 500 seeded random portfolios. The POJK 42/2015 Lampiran I formula is not text-extractable; the BCBS form is the reference.

## 2. LCR

$$\text{LCR} = \frac{\text{HQLA}}{\text{Outflows} - \min(\text{Inflows},\ 0.75 \times \text{Outflows})} \ge 100\%$$

Outflows are balance times run-off rate, inflows balance times inflow rate (POJK 42/2015 Pasal 2(2), 41(3), 41(5)).

| outflow category | rate | citation |
|---|---|---|
| Retail and micro/small stable | 5% | Pasal 17(2), 20(2) |
| Retail and micro/small less stable | 10% | Pasal 18(2), 21(2) |
| Operational deposits | 5% insured, 25% uninsured | Pasal 24(4) |
| Non-operational: non-financial corporates, sovereigns, central banks, MDBs, public entities | 20% insured, 40% uninsured | Pasal 25(2)(a) |
| Non-operational: other entities | 100% | Pasal 25(2)(b) |
| Own debt securities | 100% | Pasal 25(2)(c) |
| Secured funding | 0% (L1 or BI), 15% (L2A), 25% (RMBS / public entities), 50% (other L2B), 100% | Pasal 26 |
| Derivatives | 100% | Pasal 28(5) |
| Undrawn credit facilities | 5% retail/SME, 10% corporates, 40% banks/FIs, 100% other | Pasal 37(1) |
| Undrawn liquidity facilities | 5% retail/SME, 30% corporates, 40% banks, 100% FIs and other | Pasal 37(2) |
| Contingent funding | trade finance 3%, non-trade L/C and guarantees 5%, uncommitted revocable 0% | Pasal 39(2) |
| Other contractual outflows | 100% | Pasal 40 |

| inflow category | rate | citation |
|---|---|---|
| Secured lending | 0% (L1), 15% (L2A), 25% (RMBS), 50% (other L2B), 100% | Pasal 42(1) |
| Performing retail and micro/small | 50% | Pasal 44 |
| Performing loans to financial institutions and BI | 100% | Pasal 45(1) |
| Performing loans to non-financial corporates, sovereigns | 50% | Pasal 46 |
| Derivative receivables | 100% | Pasal 48(1) |
| Other contractual receivables | 50% | Pasal 49 |

Minimum LCR 100% (Pasal 2(4)). What POJK 19/2024 and 20/2024 changed: scope (all conventional commercial banks including KBMI 1), daily calculation and monthly/quarterly reporting for KBMI 1 from December 2024, HQLA definition wording, retail pledged-deposit criteria (Pasal 14), ILAAP basis (Pasal 51), and for NSFR the CKPN deduction (stage 2 and stage 3 only). No run-off, inflow or factor values changed.

## 3. NSFR

$$\text{NSFR} = \frac{\text{ASF}}{\text{RSF}} = \frac{\sum_c \sum_b A_{c,b}\, f^{ASF}_{c,b}}{\sum_c \sum_b A_{c,b}\, f^{RSF}_{c,b} + \text{weighted-only lines}} \ge 100\%$$

Buckets $b$: no maturity, under 6 months, 6 to 12 months, 1 year or more. Factors are in `params.py`. ASF: capital 100%; stable retail 95%; less stable retail 90%; operational deposits 50%; non-financial corporate funding 50% under one year and 100% from one year; financial-institution and central-bank funding 0% under six months, 50% from six to twelve months, 100% from one year; everything else 0% (BCBS NSF30.10-30.14; OJK annex draft sections III.B). RSF: operational deposits at banks 50%; loans to financial institutions secured by Level 1 10%; other loans to financial institutions 15% under six months, 50% six to twelve months, 100% from one year; loans to non-financial counterparties, mortgages and performing non-HQLA securities 50% under one year and 85% from one year (65% from one year when risk weight <= 35%); derivative assets 100%; committed off-balance-sheet 5% (OJK annex draft section IV).

## 4. Calibration to Bank Mandiri's Q3 2026 disclosure (bank-only)

The engine rebuilds the template as follows.

* **LCR.** Disclosed unweighted balances are multiplied by the rate of the line. For single-rate lines the statutory rate is used and checked; for mixed lines the weighted/unweighted ratio from the disclosure is used and checked to lie inside the statutory range. Lines that reproduce the POJK rate exactly: stable retail 5.00%, less stable retail 10.00%, own unsecured debt 100%, derivatives 100%, other contractual outflows 100%. Contingent funding implied 3.02% (statutory mix of 3% and 5%). These checks are independent of the disclosed ratio.
* **NSFR.** Applying the factors above to the disclosed bucket balances reproduces Mandiri's weighted column to within IDR 0.01 bn for capital, stable and less stable retail, operational deposits, operational deposits at banks, loans to financial institutions, all non-financial loan and mortgage rows, performing securities and derivative assets. This is the independent verification of the factor table. The exception is "other corporate funding", which mixes counterparties; see below.
* **Back-solve (derived, not disclosed).** Assuming the no-maturity balance at 0%, six-to-twelve-month and under-six-month non-financial balances at 50% and balances from one year at 100%, the amount of under-six-month funding at 0% (financial institutions and central banks) that reconciles the row to its disclosed weighted value is a derived figure, stored with `provenance: "derived"`. Without it the model NSFR overstates the disclosed ratio.
* **Weighted-only lines.** HQLA for NSFR, other assets (excluding derivatives), gross derivative liabilities and off-balance-sheet are disclosed only as weighted values and are passed through (about 12% of RSF).
* **HQLA.** Disclosed total HQLA is used; the disclosure gives no split by level (see DECISIONS).

### Below the minimum in stress

BCBS LCR20.5: during periods of stress it is entirely appropriate for banks to use their stock of HQLA, and supervisors will assess the situation and give guidance on usability (https://www.bis.org/basel_framework/chapter/LCR/20.htm). POJK 42/2015 Pasal 3 (read through a summarising tool; the 2024 amendments' effect on it was not confirmed): a bank unable, or potentially unable, to meet 100% must inform OJK, analyse causes, steps and expected duration, submit a liquidity analysis report and take corrective steps (reduce exposure, strengthen liquidity risk management, improve the CFP) (Pasal 3(1)-(2)); using HQLA below 100% needs OJK approval where business continuity could be disrupted (Pasal 3(3)); breaches of Pasal 3(1)-(2) can draw administrative sanctions (Pasal 63). The engine reports ratios below 100% as outputs and does not model supervisory response.

## 5. Stress and survival horizon

Scenario mechanics (shock sizes derived from sourced data in `stress_calibration.py`, see section 5a; values in `data/processed/stress_calibration.yaml`):

* Concentrated (government and SOE) withdrawal: withdrawn amount $W = s \cdot w \cdot (\text{operational} + \text{non-operational balances})$. Outflow rises by $W$ less the weighted outflow already assumed on that share; ASF falls by $0.5\,W$.
* Higher retail run-off: stable and less stable retail rates are multiplied by $m$ (capped at 100%); ASF falls by the extra run-off times 95% / 90%.
* Facility drawdown: the implied facility rate is multiplied by $m_f$ (capped at 100%).
* SBN haircut widening: HQLA falls by $h \times$ (SBN share of HQLA, 44.13%, from the consolidated report) $\times$ HQLA.

Survival horizon. With 30-day net outflow $N$ and daily decay $\rho$, the share of day $d$ is $p_d = \rho^{d-1} / \sum_{k=1}^{30} \rho^{k-1}$; cumulative outflow $C_d = N \sum_{k \le d} p_k$ for $d \le 30$ and $C_d = N + (d - 30)\,N/30$ beyond. Survival is the first day (interpolated linearly inside the day) with $C_d >$ HQLA, capped at 365.

## 5a. Calibration of shock sizes

| parameter | value | derivation | source |
|---|---|---|---|
| concentrated share $s$ | 42.8% of the bank-only corporate deposit pool | related-party deposits (government, SOE; IDR 386,496 bn, 21.4% of customer deposits, consolidated) / operational + non-operational pool (IDR 904,040 bn) | Mandiri 30 Sep 2026 consolidated statements, balance sheet "Pihak berelasi" lines |
| withdrawal $w$ | 35% | share of deposits withdrawn from BCA in the May 1998 run | BCA president director (Liputan6) |
| SBN price loss $h$ | 5.9% | 145 bp x balance-weighted modified duration 4.09 of rupiah government bonds by remaining maturity; duration of a par bond at each bucket's representative tenor (0.5, 3, 7.5, 15 years) on the 30 Nov 2026 IGSYC | ADB Asia Bond Monitor Sep 2013; Mandiri statements Note 8a |
| repo collateral $K$ | IDR 55,977 bn | 4% of rupiah customer deposits (IDR 1,399,413 bn, consolidated) | PADG 23/2025 Pasal 48(3) |
| repo haircut $h_{repo}$ | 5.8% | BI SUN haircuts (2% / 5% / 7.5%) weighted by Mandiri's maturity profile | PADG 22/2025, elucidation of Pasal 17(2) |
| daily profile $\rho$, retail multiplier $m$ = 2, facility multiplier $m_f$ = 1.5, renewal cut $q$ = 20%, TD Valas $D$ = IDR 30,000 bn | | design assumptions, no public source | `DESIGN_ASSUMPTIONS` in `stress_calibration.py` |

## 6. Contingency funding plan actions

* **Term repo of SBN** (term beyond 30 days): pledged collateral $K$ leaves unencumbered HQLA; cash $K(1-h_{repo})$ is Level 1. HQLA changes by $-K\,h_{repo}$. It is liquidity without a market sale, not an LCR improvement.
* **Stop rolling over a share $q$ of maturing performing loans:** counted inflows rise by $q \times (\text{unweighted} - \text{weighted})$ of the performing-loan line; RSF falls by the same amount times the 50% factor for loans below six months.
* **TD Valas mobilisation of $D$** with tenor beyond 30 days: HQLA $+D$ (held as Level 1 cash), no run-off inside the horizon, ASF $+D \times$ (50% for six to twelve months, 100% from one year). The inflow is foreign-currency HQLA against mostly Rupiah outflows, so it flatters the all-currency LCR; currency-specific LCR monitoring (POJK 19/2024 Pasal 51 explanation) should be watched. This is qualitative; the engine is not currency-specific.

## 7. Known simplifications

NSFR under stress moves only through ASF (HQLA used is not removed from RSF). The survival tail beyond day 30 is flat at the 30-day average. Currency-specific LCR is not modelled; the template is the aggregate Rupiah-equivalent template the bank publishes.
