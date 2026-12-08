---
title: "The ratio was fine. The Monday meeting was not: a liquidity stress story at Bank Nusantara Sejahtera"
description: "A fictional KBMI 4 bank passes its LCR and NSFR comfortably, then learns in a combined stress that its liquidity runs out in 11 days. What the ALCO decided, who owns each action, and what each one costs."
pubDate: 2026-12-12
author: "Fajaranz"
tags: ["alm", "treasury", "liquidity", "lcr", "alco", "stress-testing"]
image:
  url: "/api/images/liquidity-stress-alco-story.png"
  alt: "Cumulative net outflow under four stress scenarios against the HQLA stock"
---

> **Illustrative scenario. The bank and characters are fictional; balance sheet scale is calibrated to public Q3 2026 disclosures.** Scale and ratios come from the published Q3 2026 LCR and NSFR templates of a large Indonesian bank (Bank Mandiri, bank-only, position 30 September 2026). Nothing in the story, no decision, meeting or person, describes that bank or any real institution or regulator. Stress shocks are sized from public data: the bank's own financial statements, Bank Indonesia rules, the 2013 bond sell-off and the 1998 run on BCA. The remaining design choices are named in the text.

## The number on the first slide

Bank Nusantara Sejahtera is a fictional KBMI 4 bank. On the first slide of the Monday ALCO pack, the Head of Treasury showed the regulatory ratios as of the Q3 2026 reporting position: a Liquidity Coverage Ratio (LCR) of 125.77% and a Net Stable Funding Ratio (NSFR) of 108.82%. The minimum for both is 100%.

The numbers behind them were large. High-Quality Liquid Assets (HQLA) stood at IDR 364,113 bn. Thirty-day weighted outflows were IDR 588,245 bn, counted inflows IDR 298,746 bn, and net outflows IDR 289,499 bn. Available stable funding was IDR 1,541,493 bn against required stable funding of IDR 1,416,502 bn.

The CFO, who had seen both ratios clear the minimum for several quarters, asked the obvious question. "Is there anything on this page I should worry about?"

"Not on this page," the Head of Treasury said. "The ratio tells you that the 30-day total is covered. It does not tell you when the money leaves, or who it belongs to. Slide four does."

## What the ratio does not say

Slide four was a stress run. The treasury team had rebuilt the LCR and NSFR from the regulation and the bank's own weighted balances, line by line, and then shocked the rebuilt book. The rebuild matched the reported ratios to within rounding. That mattered, the Head of Treasury said, because a stress test on a model that does not reproduce the reported ratio is a stress test of something else.

Four scenarios were on the slide. None of the shock sizes was invented by the treasury team. Each came from something that had happened, or from a rule.

- **Concentrated withdrawal.** Like other state-owned banks, Bank Nusantara Sejahtera holds a large block of deposits from government bodies and state-owned enterprises. The calibration bank's own September 2026 financial statements put related-party deposits of this kind at IDR 386,496 bn, 21.4% of customer deposits. The scenario withdraws 35% of that block within thirty days, the share of deposits BCA's president director says left BCA in the panic of May 1998.
- **Market-wide shock.** Between end-May and end-July 2013, during the taper tantrum, Indonesian government bond yields rose by 145 to 250 bp across the curve, according to the Asian Development Bank. The scenario takes the low end, 145 bp, and applies it to the bank's rupiah government bond book. The financial statements give that book's remaining-maturity profile, and its modified duration of 4.1 gives a price loss of 5.9%. Retail run-off doubles and facility drawdowns rise by half. Those two multipliers have no public source and are labelled as design choices.

| scenario | LCR | NSFR | days until HQLA is exhausted |
|---|---|---|---|
| Regulatory baseline | 125.77% | 108.82% | 37.7 |
| Government and SOE deposits: 35% withdrawn | 94.88% | 104.05% | 17.5 |
| 2013-size bond sell-off, higher retail run-off | 108.05% | 106.42% | 32.4 |
| Both together | 83.94% | 101.64% | 11.0 |

The second row caught the CRO's attention. "That one alone takes us below 100%," she said. "And it is money we think of as safe."

"It is safe until a policy decision moves it," the Head of Treasury said. "Government and state-company treasuries move balances for reasons that have nothing to do with us. The LCR adds up the whole thirty days. If that money moves in the first week, the stock of liquid assets is consumed faster than the ratio implies. We spread the thirty-day outflow over the days with a front-loaded profile. The profile is an assumption. Read the days as a ranking of scenarios, not as a forecast."

The last row was the one nobody had expected. Together the LCR falls to 83.94% and the liquid assets last 11 days.

## The argument about the large depositors

The Head of Corporate Banking objected to the first scenario, and the objection deserves to be recorded accurately. Government and SOE clients were among the bank's most stable relationships, and a 1998 bank run was not a forecast of anything he recognised.

"It is not a forecast," the CRO said. "It is a measure of how much we depend on one block of money, sized by the only Indonesian bank run we have numbers for. The concentration is real: it is in our own statements. What we do not publish is the concentration inside that block. If five clients hold most of it, losing 35% of it is the mild case. I would rather we measured it than argued about it."

That became the first decision. The bank would produce a monthly report of its largest depositors, including the government and SOE block by client, and test the scenario on the measured figures.

## Three actions, and what each one does

The Head of Treasury then walked through three actions applied to the combined scenario. Each was measured alone and then in sequence.

**A repo of government securities with Bank Indonesia.** Bank Indonesia lets a bank repo the securities that meet its macroprudential liquidity buffer up to 4% of its rupiah deposits (PADG 23/2025). For the calibration bank that is about IDR 55,977 bn of bonds. Bank Indonesia's haircuts for monetary operations are 2% under one year, 5% for one to five years and 7.5% beyond (PADG 22/2025). Weighted by the bank's own maturity profile, the haircut is 5.8% and the cash raised is IDR 51,360 bn. It does not raise the LCR. Government securities are already Level 1 HQLA, so pledging them swaps Level 1 securities for Level 1 cash less the haircut. The LCR falls by 0.75 percentage points, a cost of IDR 3,154 bn of HQLA. "What we buy is the ability to monetise bonds without selling them into a market that has just repriced them," the Head of Treasury said. "Neither the ratio nor our survival metric captures that benefit, so the numbers understate it."

**Stopping the roll-over of a share of maturing performing loans.** Part of the maturing performing-loan book is assumed to be renewed, which is why the regulatory inflow rate on it is below 100%. Cutting renewals on a fifth of it, a design choice, lets more of it count as inflow: IDR 5,241 bn more counted inflows, an LCR gain of 1.05 percentage points and an NSFR gain of 0.19 points, because required stable funding falls by IDR 2,620 bn. The Head of Corporate Banking accepted this action on one condition: it would apply to maturing exposures only, never to committed facilities. The model treats committed facilities separately and does not touch them.

**Mobilising foreign-currency time deposits (TD Valas).** A drive for IDR 30,000 bn equivalent of time deposits with tenors beyond thirty days, about 7% of the calibration bank's foreign-currency deposits. The size is a design choice. It adds IDR 30,000 bn of HQLA, no run-off inside the horizon, and IDR 15,000 bn of available stable funding. Alone it lifts the LCR by 7.10 percentage points and the NSFR by 1.06 points. The CRO added a caveat: the new inflow is mostly foreign-currency liquid assets set against mostly rupiah outflows, which flatters the all-currency LCR, so the currency-level liquidity monitoring should be watched.

In sequence, the three actions move the combined-scenario LCR from 83.94% to 91.43% and the NSFR from 101.64% to 102.89%.

The CFO looked at the last number. "91%. That is not 100%."

"No," the Head of Treasury said. "Before the actions, the gap to the minimum in the combined scenario is IDR 67,846 bn. After all three it is IDR 35,759 bn. The plan closes about half of it. I would rather show you the hole than size the actions until the page looks clean."

## What the meeting decided

The ALCO recorded four decisions.

1. **Measure concentration (CRO, with the Head of Corporate Banking).** Produce a monthly largest-depositor report, with the government and SOE block broken down by client, and rerun the scenario on it. Owner: CRO. Cost: reporting effort; no balance-sheet cost.
2. **Pre-arrange the repo line (Head of Treasury).** Document and test the Bank Indonesia repo process so that IDR 51,360 bn of cash can be raised on the day. Owner: Head of Treasury. Cost: IDR 3,154 bn of HQLA when drawn, which is 0.75 percentage points of LCR in the combined scenario. Not drawn in normal conditions.
3. **Launch the TD Valas programme (Head of Treasury, with the Head of Corporate Banking for client access).** Target IDR 30,000 bn equivalent beyond thirty days. Owner: Head of Treasury. Effect: +7.10 points of LCR and +1.06 points of NSFR. Cost: the funding premium over existing deposits, which the stress model does not price and the CFO asked Treasury to bring to the next meeting.
4. **Tighten loan renewal discipline on maturing performing exposures (Head of Corporate Banking).** Cut renewals on a defined share of the maturing book, excluding committed facilities. Owner: Head of Corporate Banking. Effect: IDR 5,241 bn of counted inflows, +1.05 points of LCR. Cost: lending volume forgone and relationship friction, to be reported by client segment.

The residual IDR 35,759 bn shortfall was assigned to the CFO and Head of Treasury jointly, with a decision due at the next meeting. Three options were on the table: a larger HQLA buffer held in normal times, a larger TD Valas target, and a pre-agreed term funding line with the government and SOE clients themselves.

## What happens below 100%

A ratio under 100% in a stress is not automatically a breach to be hidden. The Basel framework says that during periods of stress it is entirely appropriate for banks to use their stock of HQLA, and that supervisors will then assess the situation and give guidance on usability (BCBS LCR20.5). The Head of Treasury also read out the Indonesian rule as it appears in the base regulation, POJK 42/2015 Pasal 3: a bank that cannot meet, or may not be able to meet, the 100% minimum must inform OJK, analyse the causes, steps and expected duration, submit a liquidity analysis report, and take steps such as reducing exposure, strengthening liquidity risk management and improving its contingency funding plan. Using HQLA below 100% requires OJK approval where the liquidity condition could disrupt business continuity (Pasal 3(3)). That text was read through a summarising tool and the effect of the 2024 amendments on it was not checked, so the ALCO asked Compliance to confirm it. The combined-scenario result therefore reads as a trigger for the contingency funding plan and an early conversation with the supervisor, not as a forecast of failure.

## What the CFO took away

The ratios had been right all along, the CFO told the CRO afterwards; the question they answered was narrower than the one the Board cared about. A bank can pass its LCR and still run short of liquid assets in under two weeks if the wrong depositors move first. The CRO added that the 11 days should be quoted with its assumptions attached: the front-loaded daily profile and the 1998 run rate.

## A note on the method

The fictional bank's figures come from an engine that rebuilds the LCR and NSFR from the Indonesian regulation (POJK 42/2015 and POJK 50/2017, as amended by POJK 19/2024 and POJK 20/2024) and the published weighted balances. Where the published template does not reveal how a line is composed, the engine says so and uses the disclosed ratio. The size of each shock is taken from a public source: the calibration bank's financial statements, Bank Indonesia's PADG 22/2025 and 23/2025, the Asian Development Bank's account of 2013 and BCA's account of 1998. The daily outflow profile, the retail and facility run-off multipliers, the loan-renewal cut and the TD Valas size have no public source and are labelled design choices. The technical write-up describes the equations, the tests and the limitations, and the [repository](https://github.com/alfajr666/alm-basel3-liquidity-engine) holds the code, sources and an executable [notebook](https://colab.research.google.com/github/alfajr666/alm-basel3-liquidity-engine/blob/main/notebooks/lcr_nsfr_liquidity_engine.ipynb).
