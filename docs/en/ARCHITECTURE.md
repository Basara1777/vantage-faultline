# Architecture · Offline contract 2.0.0

[Evidence guide](README.md) · [Build instructions](../../README.md#build-verify-and-host) · [JSON Schema](../../faultline-2.0.schema.json)

The browser runs without a server or language model. The public build contains a short, fixed aggregate brief and three independent fictional cases. Licensed match reconstruction runs separately on an authorized machine.

| Stage | Code | Responsibility |
|---|---|---|
| Local replay | [grid.py](../../grid.py), [ingest.py](../../ingest.py) | Stream the two inputs, reconcile identity and score, isolate unsupported rollbacks and flag quality failures. |
| Frozen evidence | [timing.py](../../timing.py), [validate_v2.py](../../validate_v2.py) | Split by series, count exposure, estimate time to follow, enumerate assignments and adjust within each family. |
| Schedules and comparisons | [constraints.py](../../constraints.py), [review_cases.py](../../review_cases.py) | Solve temporal constraints and retrieve nearby signed gaps. |
| Exchange | [contract.py](../../contract.py), [phase2_gate.py](../../phase2_gate.py) | Produce and check the versioned snapshot. Compare legacy and current gates when the earlier local snapshot is available. |
| Public build | [build_web.py](../../build_web.py), [ui](../../ui), [timing_engine.mjs](../../timing_engine.mjs) | Embed the schema, synthetic output, aggregate text, independent interval solver and interface into [one HTML file](../../web/index.html). |

## What stays frozen

The snapshot requires `version`, `source`, `shift_ms`, `tolerance_ms` and `cases`. Version 2.0.0 freezes a 1,000 ms perturbation and 250 ms comparison tolerance. Times use milliseconds, positions use centimetres and missing values use null. The schema digest over UTF-8 with LF endings is `11c25c56ff7348533f15a1c67ab4d94d76fb927c62bda17a72bd264fd284ddcc`.

Each case carries an exploratory flag, scope, rule, digest, evidence and rounds. The rule records its source, trigger, observability, skills, windows, deadline, optional budget and policies. An opponent hypothesis requires confirmed=false. The own-team scope requires confirmed=true and a real coach decision outside the software.

Statistics refer to the first two actions under the original five-second window, even in three-action examples. Assignment counts use decimal strings. A missing q-value can indicate a sample outside a test family. In What-If Mode the original counts, curves, tests and rotation stay frozen. The browser recomputes eligible baselines, schedules, slack and nearest examples. A review refers to the selected pair and scenario.

## Two implementations

Python expresses time differences as upper bounds and checks the closure for a negative cycle. It can reduce a conflict to an irreducible constraint set. JavaScript solves the supported two- and three-action shapes by interval bounds. The older Python follow policy allowed at least an equal delay. Contract 2.0.0 uses exact equal delay for Rigid Follow and a separate earliest feasible time for Min-Shift.

The engine separates paper feasibility from observability. A proposed time at or beyond the observation horizon makes the display unknown. If there is no proposed last time, gap search cannot invent one. A fixed but reversed proposal can still retrieve a comparison. Matching uses case-local indices and every signed gap, with patch labels visible for review.

## Trust and reproducibility

Use the [synthetic verification commands](../../README.md#synthetic-verification-without-grid-access). The [scenario generator](../../parity.py) and [independent checks](../../check_engine.cjs) compare 1,152 synthetic scenarios in Node and Edge. [Browser checks](../../check_workbench.cjs) cover controls, malformed imports, frozen evidence, matching and export. A separate pilot replay agreed on 374 rounds and 5,863 team casts. That replay covered two pilots only. Agreement between implementations leaves tactical validity open.

The file picker reads locally. Import checks include exact version, source, structure, cross-field consistency and a SHA-256 digest of sorted compact ASCII-escaped rule JSON. A digest detects a stale rule but cannot authenticate provenance. Use only trusted snapshots. Keep licensed input, round-level derivatives, exports and printed briefs on the authorized device. Public distribution is limited to the reviewed synthetic build and aggregate findings.
