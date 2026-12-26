# Data audit · What a cast can tell us

[Evidence guide](README.md) · [Methods](METHODOLOGY.md) · [Screen results](VALIDATION_V2.md)

The audit used the [pinned GRID starter](https://github.com/cloud9esports/stl-hackathon-2026-grid-starter/tree/af2355877299e99b27e247951415e6fb5a40fc82). The three populations below answer different questions. The event-level quality rate from the small audit applies only to that audit.

## 1. Index coverage

The index contained 857 series across VCT Americas (106), Masters Toronto (24) and Game Changers (727). There were 1,983 valid finished maps and 40,595 rounds by score. Across 1,094 observed team–map combinations, the 25th, 50th and 75th percentiles were 24, 56 and 93 rounds. Only 249 combinations reached 100 rounds before splitting by side or lineup. Cloud9 and Cloud9 GC had separate Lotus totals of 289 and 147.

The VCT scan covers 2025 Americas and Toronto. International participation gives some cross-region examples. Generalization to all four regional leagues, the 2026 VCT season or a later patch remains untested.

| Map identifier | Finished maps | Map identifier | Finished maps |
|---|---:|---|---:|
| Haven | 396 | Lotus | 330 |
| Split | 221 | Ascent | 184 |
| Pearl | 174 | Sunset | 138 |
| Bind | 127 | Icebox | 115 |
| Fracture | 92 | Corrode | 78 |
| Breeze | 73 | Abyss | 52 |
| Summit (as supplied) | 3 | | |

The full index spans 32 patch labels. Major 10 includes minor versions 00, 01 and 03–11. Major 11 includes 00, 04, 06, 07 and 09. Major 12 includes 01–11. Major 13 includes 00, 01, 02, 04 and 05. The model retains patch labels and permits temporal transfer across patches. A changed ability may invalidate a proposed comparison.

## 2. Deep audit of 11 series, all maps

Across 41,139 envelopes and 42,810 events, 16,636 ability casts carried caster XY and an integer game clock. For 16,619 casts the envelope timestamp included a nonzero millisecond part within the second. Relative timing uses elapsed envelope time since freeze end. Pauses, batching and the sampling process limit precision.

Of 17,985 supplements, 16,615 joined to cast events, covering 99.87% of casts. There were 21 casts without a supplement and 1,370 supplement-only records. Among joins, 16,536 had acceptable quality, 75 exceeded the frame-gap limit and four lacked the later frame. Median bracketing intervals were 1,000 ms across 5,417 acceptable Americas pairs and 201 ms across 12,001 GC NA pairs. These samples cannot reconstruct a continuous trajectory.

Ten retractions and 515 round starts yielded 513 freeze ends and decisions. Counting starts would overstate the denominator. No duplicate event IDs, broken sequence runs or contradictory join fields were found in this audit.

| Question | Observation and limit |
|---|---|
| Could a teammate have traded? | Of 3,620 kills, 3,601 were inside live rounds. Counting distinct answering kills by another teammate against the original killer yielded 529, 648 and 798 candidates within 2, 3 and 5 seconds. Visibility and intent remain unknown. |
| Can we infer a flash assist? | There were 1,374 generic assist increments. The audit found no reliable victim-specific blind duration or flash-assist attribution. |
| Can we identify utility impact? | 15,350 player damage events contained source entries, including 97 unknown entries. A source name cannot uniquely identify a cast. No reliable independent utility-destruction stream was found in the sample. |

## 3. Current screening population

| Competition | Indexed series | Valid finished maps / rounds | Replayed series | Replayed maps / rounds | Further team-round exclusions |
|---|---:|---:|---:|---:|---:|
| VCT Americas | 106 | 265 / 5,557 | 103 | 256 / 5,381 | 181 |
| Masters Toronto | 24 | 57 / 1,235 | 21 | 53 / 1,144 | 0 |
| Total | 130 | 322 / 6,792 | 124 | 309 / 6,525 | 181 |

All 130 file pairs were read through the end. One Toronto series had no qualifying map. Unsupported retractions excluded seven Americas and four Toronto maps. Two more Americas maps failed boundary checks. Quarantining a session can remove additional valid observations and introduce selection bias.

The two team perspectives yield 6,525 × 2 − 181 = **12,869 team-rounds**. Of 61,301 casts in eligible openings, 61,228 had usable positions, 69 exceeded the gap limit and four lacked a later frame. A verified time can survive suppression of an unreliable position.

## Field guide for the current pipeline

| Record | Interpretation | Guard |
|---|---|---|
| Game and active roster | Title, series, session, game, team ID, map, side and active player–agent mapping | Require a valid finished VALORANT game. Check round sequence, scores and exact identity. Separate competitions. |
| Envelope and state | `occurredAt`, sequence number and events. Read full freeze-end state for side and loadout. | Respect feed restarts. A shared timestamp gives no direction. Isolate unsupported rollbacks. |
| Cast | `player-used-ability`, actor ID and ability target. Join `grid_event_id` to the event ID and cross-check identity, game, ability and time. | Quarantine conflicting or unpaired target-team telemetry in the effective window. An absent record leaves use unconfirmed. |
| Time and contact | Truncate each timestamp to integer milliseconds before subtraction. The observation ends at the earliest of 20 s, first elimination on either team and round decision. | Exclude the right endpoint. Contact at the cutoff can explain truncation without entering the cast window. |
| Origin Zone | For acceptable interpolated positions, floor each signed XY coordinate in centimetres divided by 1,000. | A 10 m grid describes the caster. Aim, landing, coverage and hit are separate quantities. Suppress missing or unreliable coordinates. |

Implementation · [Replay](../../grid.py) · [Batch ingestion](../../ingest.py) · [Pilot audit](../../audit_val.py) · [Opening trials](../../timing.py)
