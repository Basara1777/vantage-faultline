# Validation · What survived the screen?

[Evidence guide](README.md) · [Population and exclusions](DATA_AUDIT.md) · [Methods](METHODOLOGY.md) · [Frozen protocol at commit 18a96d4](https://github.com/Basara1777/vantage-faultline/blob/18a96d4/docs/PROTOCOL_V2.md)

**Zero of 551 candidate pairs met the original demonstration criteria.** The screen did not establish a reliable tactical weakness. It identified specific openings for video review and a useful distinction between two kinds of timing margin.

## Pre-scan criteria · 18 December 2026

Of 636 groups, 74 had at least four series. Hold out the last two whole series chronologically within each group. Require at least five complete-window hits across at least two earlier series. Carry every qualifying directed pair into testing, 509 from Americas and 42 from Toronto. No round outcomes enter selection.

| Criterion | Count | Definition |
|---|---:|---|
| Descriptively stable | 52 | At least one hit and more than the exposure expectation in each later series, at least four combined and at least half of complete opportunities. |
| Tight follower margin | 23 | Among complete hits, median remaining time to the five-second upper bound at most 1,000 ms. |
| Contrary evidence available | 537 | A delay, reversal or a missed follow with a contact cue to investigate. |
| All three | **0** | The smallest median follower margin among stable pairs was 1,819.5 ms. |
| Exposure / conditional q ≤ 0.10 | 1 / 0 | Separate families of 551 tests each. Neither joint statistical gate nor the full screen passed for any pair. |
| Heatmap comparison candidates | 119 | At least four hits, conditional p > 0.10 and a change after rotating the eligible subset. |

Rows overlap. Only 534 exposure and 369 conditional tests had varying reassigned counts. The minimum conditional q was about 0.9692. Interpret these as exploratory screens. Reusing the same later series to discover another margin requires fresh validation.

## Cloud9 · Lotus attack · VCT Americas

**Check the exception first.** Of 20 later attack rounds, 14 triggered Haunt, 13 had a complete window and 12 contained Arc Rose within it. The series contributed 4/4 and 8/9. The exposure test gave p = 0.000119 and q = 0.0653. The conditional test gave p = 0.00617 and q = 0.9692. A small unadjusted p-value alone would change the interpretation.

The original median **follower margin** was 4,099.5 ms across complete hits. After the zero result we looked at **lead delay with a fixed follower**. This exploratory measure yielded 30 leads across the scan. For Lotus, 11 of the 12 hits also satisfied an assumed 15 s deadline. Median lead margin among those baselines was 894 ms.

| Delay Haunt by one second | Feasible | Conflict | Unknown |
|---|---:|---:|---:|
| Hold Arc Rose fixed | 3 | 8 | 0 |
| Shift both by one second under the deadline | 11 | 0 | 0 |
| Hold Arc Rose fixed and allow up to one second of reversal | 11 | 0 | 0 |

These are rule checks on eligible baselines. **8/11 is not a failure probability.** Five baselines had a historical comparison within 250 ms of the proposed gap. Two had a comparison on the same patch and in the same lead Origin Zone. One reversal, three damage cues and one teammate-loss cue were available for review, with possible overlap. Contact may follow a cast. No causal attribution follows from timing.

Ask whether the players shared a cue, whether the second player could wait and whether 15 s has tactical meaning. The interactive 301 ms example uses a separate fictional team.

## Wolves · Split attack · Masters Toronto

Cyber Cage → Dark Cover produced 22 rounds, 13 triggers, 12 full windows and six hits. In ten co-observed opportunities the conditional expectation was 4.316, p = 0.1701 and q = 1. Three delays and two reversals offered contrasts.

Nine opportunities remained visible for 20 seconds with usable coordinates. Within-series rotation changed **4/9 to 0/9** while preserving both players' time and origin distributions. Individual heatmaps cannot recover this pairing. The public Echo example uses ten invented rounds and starts at 5/10.

## Sentinels · Pearl attack · Denominator check

The pilot followed Stealth Drone → Nebula / Dissipate. The latter event label alone cannot tell us which effect occurred.

| Measure | Earlier six series | Later four series |
|---|---:|---:|
| Attack rounds / triggers | 78 / 45 | 37 / 14 |
| Earlier count over all triggers | 20/45 | 4/14 |
| Complete hits / complete triggers | 19/41 | 3/11 |
| Complete hits / co-observed complete triggers | 19/28 | 3/7 |
| Early follow in a short window / censored before follow | 1 / 3 | 1 / 2 |
| Five-second cumulative follow by Kaplan–Meier | 45.30% | 31.62% |

The later all-round pilot test gave p = 0.0443 and its co-observed version gave 0.7016. Under the revised exact tests, three hits compared with 1.207 expected under exposure (p = 0.08883) and 3.0625 conditional (p = 0.875). Both the denominator and randomization design changed. This separate pilot split differs from the two-series screen.

## Limits of replication

A separate seven-series Cloud9 GC pilot produced ten earlier eligible three-action examples in 44 attack rounds and only one complete later example. Pooling it with VCT Cloud9 would overstate support. No human agreement, time saving or tactical correctness estimate is available. The [pilot protocol](COACH_PILOT.md) separates those questions from [software verification](ARCHITECTURE.md).
