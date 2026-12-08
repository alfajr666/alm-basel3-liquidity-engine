---
title: "The ratio was fine. The Monday meeting was not: a liquidity stress story at Bank Nusantara Sejahtera"
description: "A fictional KBMI 4 bank passes its LCR and NSFR comfortably, then learns in a combined stress that its liquidity runs out in 14 days. What the ALCO decided, who owns each action, and what each one costs."
pubDate: 2026-12-12
author: "Fajaranz"
tags: ["alm", "treasury", "liquidity", "lcr", "alco", "stress-testing"]
image:
  url: "/api/images/liquidity-stress-alco-story.png"
  alt: "Cumulative net outflow under four stress scenarios against the HQLA stock"
---

> **Illustrative scenario. The bank and characters are fictional; balance sheet scale is calibrated to public Q3 2026 disclosures.** Scale and ratios come from the published Q3 2026 LCR and NSFR templates of a large Indonesian bank (Bank Mandiri, bank-only, position 30 September 2026). Nothing in the story, no decision, meeting or person, describes that bank or any real institution or regulator. Stress shocks and action sizes are illustrative assumptions.

## The number on the first slide

Bank Nusantara Sejahtera is a fictional KBMI 4 bank. On the first slide of the Monday ALCO pack, the Head of Treasury showed the regulatory ratios as of the Q3 2026 reporting position: a Liquidity Coverage Ratio (LCR) of 125.77% and a Net Stable Funding Ratio (NSFR) of 108.82%. The minimum for both is 100%.

The numbers behind them were large. High-Quality Liquid Assets (HQLA) stood at IDR 364,113 bn. Thirty-day weighted outflows were IDR 588,245 bn, counted inflows IDR 298,746 bn, and net outflows IDR 289,499 bn. Available stable funding was IDR 1,541,493 bn against required stable funding of IDR 1,416,502 bn.

The CFO, who had seen both ratios clear the minimum for several quarters, asked the obvious question. "Is there anything on this page I should worry about?"

"Not on this page," the Head of Treasury said. "The ratio tells you that the 30-day total is covered. It does not tell you when the money leaves, or who it belongs to. Slide four does."

## What the ratio does not say

Slide four was a stress run. The treasury team had rebuilt the LCR and NSFR from the regulation and the bank's own weighted balances, line by line, and then shocked the rebuilt book. The rebuild matched the reported ratios to within rounding. That mattered, the Head of Treasury said, because a stress test on a model that does not reproduce the reported ratio is a stress test of something else.

Four scenarios were on the slide.

| scenario | LCR | NSFR | days until HQLA is exhausted |
|---|---|---|---|
| Regulatory baseline | 125.77% | 108.82% | 37.7 |
| Top-20 corporate depositors withdraw | 103.30% | 105.63% | 31.0 |
| Market shock: wider SBN haircut, higher retail run-off | 108.50% | 106.42% | 32.5 |
| Both together | 91.03% | 103.23% | 14.4 |

The second row caught the CRO's attention. "103% is a pass," she said. "Why is it 31 days?"

"Because the money leaves early," the Head of Treasury said. "The LCR adds up the whole thirty days. If the large depositors move in the first week, the stock of liquid assets is consumed faster than the ratio implies. We spread the thirty-day outflow over the days with a front-loaded profile. The profile is an assumption. Read the days as a ranking of scenarios, not as a forecast."

The last row was the one nobody had expected. Neither shock alone breaches 100%. Together the LCR falls to 91.03% and the liquid assets last 14.4 days.

## The argument about the large depositors

The Head of Corporate Banking objected to the first scenario, and the objection deserves to be recorded accurately. The twenty largest corporate depositors were also the bank's most valuable relationships. Assuming they all leave, in full, inside thirty days, was not a forecast of anything he recognised.

"It is not a forecast," the CRO said. "It is a calibration of how much we depend on them. The assumption is that they hold 10% of corporate deposits. We do not publish that number and the model does not know it. If the real share is lower, the stress is milder. If it is higher, it is worse. I would rather we measured it than argued about it."

That became the first decision. The bank would produce a monthly top-20 depositor concentration report and replace the assumption with the measured share. Until then, the stress would carry the assumption on its face.

## Three actions, and what each one does

The Head of Treasury then walked through three actions applied to the combined scenario. Each was measured alone and then in sequence.

**A term repo of government securities with Bank Indonesia or in the interbank market.** The action raises IDR 37,320 bn of cash. It does not raise the LCR. Government securities are already Level 1 HQLA, so pledging them swaps Level 1 securities for Level 1 cash less the repo haircut. The LCR falls by 0.50 percentage points, a cost of IDR 1,964 bn of HQLA. "What we buy is the ability to monetise bonds without selling them into a market that has just repriced them," the Head of Treasury said. "Neither the ratio nor our survival metric captures that benefit, so the numbers understate it."

**Stopping the roll-over of a share of maturing performing loans.** Part of the maturing performing-loan book is assumed to be renewed, which is why the regulatory inflow rate on it is below 100%. Cutting renewals lets more of it count as inflow: IDR 5,241 bn more counted inflows, an LCR gain of 1.24 percentage points and an NSFR gain of 0.19 points, because required stable funding falls by IDR 2,620 bn. The Head of Corporate Banking accepted this action on one condition: it would apply to maturing exposures only, never to committed facilities. The model treats committed facilities separately and does not touch them.

**Mobilising foreign-currency time deposits (TD Valas).** A drive for IDR 30,000 bn equivalent of time deposits with tenors beyond thirty days. It adds IDR 30,000 bn of HQLA, no run-off inside the horizon, and IDR 15,000 bn of available stable funding. Alone it lifts the LCR by 7.67 percentage points and the NSFR by 1.06 points. The CRO added a caveat: the new inflow is mostly foreign-currency liquid assets set against mostly Rupiah outflows, which flatters the all-currency LCR, so the currency-level liquidity monitoring should be watched.

In sequence, the three actions move the combined-scenario LCR from 91.03% to 99.53% and the NSFR from 103.23% to 104.48%.

The CFO looked at the last number. "99.53%. That is not 100%."

"No," the Head of Treasury said. "After all three, we are IDR 1,823 bn short of the minimum in the combined scenario. Before them the gap was IDR 35,100 bn. The plan closes almost all of the gap and leaves a small, specific hole. I would rather tell you about the hole than size the actions until the page looks clean."

## What the meeting decided

The ALCO recorded four decisions.

1. **Measure concentration (CRO, with the Head of Corporate Banking).** Produce a monthly top-20 depositor report and replace the assumed 10% share in the stress. Owner: CRO. Cost: reporting effort; no balance-sheet cost.
2. **Pre-arrange the repo line (Head of Treasury).** Document and test the Bank Indonesia and interbank repo process so that IDR 37,320 bn of cash can be raised on the day. Owner: Head of Treasury. Cost: IDR 1,964 bn of HQLA when drawn, which is 0.50 percentage points of LCR in the combined scenario. Not drawn in normal conditions.
3. **Launch the TD Valas programme (Head of Treasury, with the Head of Corporate Banking for client access).** Target IDR 30,000 bn equivalent beyond thirty days. Owner: Head of Treasury. Effect: +7.67 points of LCR and +1.06 points of NSFR. Cost: the funding premium over existing deposits, which the stress model does not price and the CFO asked Treasury to bring to the next meeting.
4. **Tighten loan renewal discipline on maturing performing exposures (Head of Corporate Banking).** Cut renewals on a defined share of the maturing book, excluding committed facilities. Owner: Head of Corporate Banking. Effect: IDR 5,241 bn of counted inflows, +1.24 points of LCR. Cost: lending volume forgone and relationship friction, to be reported by client segment.

The residual IDR 1,823 bn shortfall was assigned to the CFO and Head of Treasury jointly, with a decision due at the next meeting on whether to close it with additional HQLA or with a larger TD Valas target.

## What happens below 100%

A ratio under 100% in a stress is not automatically a breach to be hidden. The Basel framework says that during periods of stress it is entirely appropriate for banks to use their stock of HQLA, and that supervisors will then assess the situation and give guidance on usability (BCBS LCR20.5). The Head of Treasury also read out the Indonesian rule as it appears in the base regulation, POJK 42/2015 Pasal 3: a bank that cannot meet, or may not be able to meet, the 100% minimum must inform OJK, analyse the causes, steps and expected duration, submit a liquidity analysis report, and take steps such as reducing exposure, strengthening liquidity risk management and improving its contingency funding plan. Using HQLA below 100% requires OJK approval where the liquidity condition could disrupt business continuity (Pasal 3(3)). That text was read through a summarising tool and the effect of the 2024 amendments on it was not checked, so the ALCO asked Compliance to confirm it. The combined-scenario result therefore reads as a trigger for the contingency funding plan and an early conversation with the supervisor, not as a forecast of failure.

## What the CFO took away

The ratios had been right all along, the CFO told the CRO afterwards; the question they answered was narrower than the one the Board cared about. A bank can pass its LCR and still run short of liquid assets in two weeks if the wrong depositors move first. The CRO added that the 14.4 days should be quoted with the assumption attached until measured concentration replaces it.

## A note on the method

The fictional bank's figures come from an engine that rebuilds the LCR and NSFR from the Indonesian regulation (POJK 42/2015 and POJK 50/2017, as amended by POJK 19/2024 and POJK 20/2024) and the published weighted balances. Where the published template does not reveal how a line is composed, the engine says so and uses the disclosed ratio. The stress shocks, the daily outflow profile and the sizes of the three actions are illustrative choices, not facts about any bank. The technical write-up describes the equations, the tests and the limitations, and the [repository](https://github.com/alfajr666/alm-basel3-liquidity-engine) holds the code, sources and an executable [notebook](https://colab.research.google.com/github/alfajr666/alm-basel3-liquidity-engine/blob/main/notebooks/lcr_nsfr_liquidity_engine.ipynb).
