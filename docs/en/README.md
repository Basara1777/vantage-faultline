# FAULTLINE · Evidence guide

[Launch Scout Brief](https://basara1777.github.io/vantage-faultline/) · [Watch the 2:50 walkthrough](https://www.youtube.com/watch?v=-ejRvO4s6HY) · [Inspect the development evidence](../../AI_SHOWCASE.md)

**Which round would you review first?** On Cloud9's Lotus attack, Haunt was followed by Arc Rose within five seconds in 12 of 13 complete opportunities. Start with the exception. Look for a common cue, a change of plan or a reason to wait. The feed alone cannot distinguish them.

| What a reviewer can check | Where to look | Evidence boundary |
|---|---|---|
| Why 13 opportunities remain from 20 rounds | [Data audit](DATA_AUDIT.md) and [validation](VALIDATION_V2.md) | Public match evidence is aggregate only. |
| Why 12 hits still leave the rule open to challenge | [Methodology](METHODOLOGY.md) | The conditional result has q = 0.9692 across the tested family. |
| Why the original screen returned zero | [Frozen criteria and results](VALIDATION_V2.md) | The later lead-delay measure is exploratory. |
| How to reproduce a 301 ms adjustment | [Worked example](METHODOLOGY.md#why-301-ms) and [verification commands](../../README.md#synthetic-verification-without-grid-access) | Signal / Cascade is invented. |
| What happens when a coach changes the rule | [Architecture and exchange format](ARCHITECTURE.md) | Only the proposed schedule, eligible baselines and comparisons change. |
| What still needs human judgment | [Coach review protocol](COACH_PILOT.md) | No participant results or time savings are claimed. |

## A second way to challenge the result

Open the synthetic demo, select **Echo / Crosswind** and switch the heatmap to **Within-Series Shifted Control**. Both origin distributions stay fixed while the number of timely pairs falls from five to zero. The analogous historical comparison used a different denominator, four of nine to zero of nine. Each shift demonstrates information lost by looking at one player at a time. The exact tests use the original sample and a larger set of assignments.

These pages explain the current release in English. The earlier Chinese research notes preserve the development history. Replaying licensed matches requires separate authorization under the [starter license](https://github.com/cloud9esports/stl-hackathon-2026-grid-starter/blob/main/LICENSE.md).
