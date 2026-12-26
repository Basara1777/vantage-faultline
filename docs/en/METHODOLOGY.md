# From a cast pair to a review question

[Evidence guide](README.md) · [Data definitions](DATA_AUDIT.md) · [Validation](VALIDATION_V2.md)

FAULTLINE separates three questions. How often did a second player act within five seconds? How unusual was that count under a specified reassignment of rounds? Which proposed timings satisfy an analyst's rule? None identifies what caused an action or changed a round outcome.

## Count opportunities first

Group by competition, team ID, map, side and the mapping from player IDs to agents. Compare distinct abilities owned by different people. If one person appears on both sides of the candidate across rounds, reject it. Exclude dirty observations. Use the first A in the opening and the earliest B **strictly after** A. When no later charge exists, retain the latest earlier or simultaneous B for diagnosis. A negative gap is reversed. Zero is tied regardless of the cohort median.

Let H be the earliest of first elimination on either team, round decision and 20,000 ms after freeze end. Events at H are excluded. With a trigger at a, a complete opportunity requires **a + 5,000 < H**. A hit requires **1 ≤ b − a ≤ 5,000 ms**.

| Example (invented) | Complete-window count | All-trigger curve |
|---|---|---|
| A at 2 s, B at 4 s, H at 9 s | One hit in one opportunity | Follow at 2 s |
| A at 2 s, B at 4 s, H at 7 s | Excluded because the endpoint is unobserved | Follow at 2 s |
| A at 2 s, no B observed, H at 5 s | Excluded | Censor at 3 s |
| A at 2 s, B only at 1 s, H at 9 s | Zero hits in one opportunity | Reversed order, no follow through 5 s |

The all-trigger curve reports one minus Kaplan–Meier survival. At each elapsed time multiply survival by one minus the fraction following among those still at risk. Process follows before removing tied censors. The second curve restricts the input to complete opportunities. First contact can change both observation length and behavior, so independent censoring is uncertain. Use the discrepancy as a sensitivity check.

## Test the pairing

Keep trigger times fixed. Assign whole second-player ability streams without replacement within each series. A donor must remain visible beyond the recipient's five-second endpoint. Preserving whole streams keeps charges together.

- **Exposure** draws from every eligible team-round in the series, including empty streams. The count can reflect a tendency to use both abilities in the same rounds.
- **Conditional** restricts both sides to complete triggers with B observed somewhere in the opening. This asks how unusual the timing is given co-observation. Conditioning can itself select a different population.

[The exact counter](../../timing.py) tracks the next trigger and the set of already assigned donors. Each legal assignment adds zero or one hit per trigger. Convolve the series histograms and divide the mass at or above the observed count by total mass for a one-sided p-value. More than 16 donors in a block yields `not_computed`. Keep a conservative placeholder of one for unavailable tests in the family correction. Report missing results as unavailable. Constant null counts give p = 1.

Apply Benjamini–Hochberg separately to each family. Shared players, economy, common cues, patches and opponents can affect exchangeability and dependence. Exact enumeration guarantees the count under these rules. It cannot validate those assumptions.

A **shifted heatmap control** rotates complete B streams by one round within each series on the fully observed, spatially usable subset. It preserves each player's joint cast-time and origin distribution. This single rearrangement illustrates lost pairing information. The p-value comes from the exact assignments above.

## Stress a stated rule

A two-action rule delays A. A three-action rule delays B with player 1 taking A and C and player 2 taking B. Adjacent gaps have inclusive lower and upper bounds. The independent deadline is measured from freeze end. An optional three-action budget caps C − A. Opponent rules are hypotheses. An own-team requirement needs explicit coach confirmation. Missing evidence or an unobservable rule can prevent a decision.

For an observed gap d in [L, U], the follower can wait another **U − d** if the lead stays put. The leader can wait another **d − L** if the follower stays put. These margins sum to U − L on one edge. A network can impose additional constraints from another edge, the deadline or the total budget.

| Policy | Permission for the last action |
|---|---|
| Fixed | Hold its original time. |
| Min-Shift | Choose the earliest feasible time at or after its original time. |
| Rigid Follow | Delay it by exactly the same amount as the perturbed action. |
| Relaxed | Hold it fixed and relax only the last lower bound, to −1,000 ms in the default example. |

Fixed slack and adaptive maximum delay describe the **perturbed action** under different permissions. Minimum shift describes the **last action** at a chosen delay. If the proposal crosses the historical observation boundary, the displayed result is unknown even if a paper schedule exists.

## Why 301 ms

In **Signal / Cascade, Round 01** the invented casts occur at 1,000, 3,000 and 3,700 ms. Move the middle cast to 4,000. Each gap must be at least 1 ms. The deadline is 4,500 ms and the initial total budget is 3,200 ms.

- Fixed puts the last action 300 ms before the middle one.
- Rigid Follow ends at 4,700 ms, beyond both the deadline and the initial budget.
- Min-Shift ends at 4,001 ms. The last action moves **301 ms**. The total span is 3,001 ms, so a 3,000 ms budget fails by one millisecond.
- Relaxed accepts the −300 ms gap if the coach permits that ordering.

The comparison panel searches other rounds in the case and phase. Every signed adjacent gap must be within 250 ms of the proposal to count as a match. Review the patch, origin and contact cues before deciding whether the situations are comparable. A similar gap can arise from a different plan.
