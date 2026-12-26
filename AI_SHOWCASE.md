# FAULTLINE · AI workflow evidence

[Launch the workbench](https://basara1777.github.io/vantage-faultline/) · [PyCharm at 02:18](https://www.youtube.com/watch?v=-ejRvO4s6HY&t=138s) · [Solver check at 02:28](https://www.youtube.com/watch?v=-ejRvO4s6HY&t=148s) · [English research guide](docs/en/README.md)

## The result I chose to keep

I entered solo. I wanted to give coaches a way to spot fragile openings. Codex helped build the screen, and **zero of 551 pairs passed**. I kept the [negative result](docs/en/VALIDATION_V2.md) and changed the question. If a coach challenges one timing assumption, which responses still fit, and which round should they inspect first?

| Decision | What the tools exposed | Evidence a judge can check |
|---|---|---|
| Separate the rosters | A name filter pooled two teams. The audit led to an exact identity check and separate reruns. | [Failing cases](https://github.com/Basara1777/vantage-faultline/commit/18a96d4) and [corrections](https://github.com/Basara1777/vantage-faultline/commit/99d0b50) |
| Inspect the sign of the gap | A PyCharm breakpoint showed a gap of −20 ms and a median of −80 ms. The observed order must stay reversed even when the reference median is negative. | [Classification code](faultline.py) and [repeatable debugger driver](debug_verify.py) |
| Split two meanings of “follow” | A Gemini review challenged the original policy. Codex turned the challenge into a regression case. PyCharm's bundled debugger verified the 301 ms recovery. | [Failing tests](https://github.com/Basara1777/vantage-faultline/commit/766450b), [solver change](https://github.com/Basara1777/vantage-faultline/commit/6ffce03) and [worked example](docs/en/METHODOLOGY.md#why-301-ms) |

**Try the decision yourself.** Open the synthetic demo on Signal / Cascade, Round 01. With a 1,000 ms delay, Rigid Follow overshoots the deadline. Min-Shift moves the last cast by 301 ms. Reduce the budget to 3,000 ms and add one millisecond to see the verdict change.

The [Devpost gallery](https://devpost.com/software/vantage-valorant-tactical-scouting) includes the cropped PyCharm test view from the video. The clean project passed 55 tests and skipped one licensed test. The [independent solver check](check_engine.cjs) matched Python on 1,152 synthetic scenarios. These checks measure software behavior. [Coach evaluation](docs/en/COACH_PILOT.md) is pending.

<details>
<summary>Development log · review decisions, debugger sessions and reproducibility</summary>

## Phase 2C · Making the exception visible

After comparing public entries, the owner approved a change to the first screen. We put the scouting question ahead of the controls. Codex separated the published Cloud9 aggregate from the fictional interactive rounds and added a scrubber and printable coach brief. A reviewer can now challenge the timing assumption and compare rounds without mistaking the 301 ms synthetic recovery for a measured Cloud9 adjustment.

Three earlier Codex research agents covered rules, competitors and coach workflows. The owner brought a separate Gemini review to the timing-policy decision. Two corrections had different origins. A roster audit caught a team-name filter that pooled different competitions. The follow-policy challenge exposed a difference between moving both actions equally and finding the smallest feasible recovery. The owner retained the negative screen and approved the narrower scope.

The replay reads the same JavaScript solver outputs used by the verdict. Switching playback leaves the scenario unchanged. During the first browser run, a new test looked for the brief on the evidence tab. We fixed the test navigation and repeated the offline and static checks. Edge printed separate one-page samples and the tests verified the aggregate and synthetic labels. The video uses a synthetic English voice, a new offline screen capture, the earlier PyCharm GUI evidence and fresh parity output. The review note shown in the demo is scripted. No coach evaluation is implied.

## Phase 2B · From solver output to coach review

On 19 December 2026 the owner requested a single-screen workspace and a strict offline boundary. Codex added invented damage and loss markers, built the static interface and checked the frozen schema and engine against both the synthetic and local exports. We kept the tested engine source intact. The browser recalculates proposed schedules but preserves the original statistical tests. Playwright checked that editing a scenario left both the curves and the test table unchanged.

A layout review found that mobile readers had to scroll past the controls to reach the answer. The timing network and recovery now appear first on small screens. A precise millisecond input supplements each slider. At the three-step boundary, a 3,000 ms budget fails and 3,001 ms works.

### PyCharm GUI evidence

In PyCharm Community 2025.2.6.5, Codex opened an isolated source-only copy in the graphical editor and ran `phase2b_suite.py` through the IDE. This local driver checked the synthetic schema and ran unittest discovery. The first command-line rehearsal hit an output encoding error on a typographic bullet. Plain ASCII separators fixed it. The IDE run discovered 56 tests, passed 55, skipped the licensed pilot as intended and exited with code 0. A separate run in the authorized workspace passed all 56. This complements the earlier automated debugger session.

The unmodified IDE screenshot stays in the owner's local evidence folder at `local/pycharm-phase2b.jpg`. Its SHA-256 is `958e7708154bdfa16c603f01bba662706bc29f2ba80e51afc5fdbe76065e862e`. The local evidence edition of this document includes the image. The public source tree excludes local captures.

### Repeat the browser checks

Run [check_workbench.cjs](check_workbench.cjs) following the [README](README.md). The suite exercises the four policies, budget boundary, changing nearest rounds, heatmap invariance, notes, JSON export, malformed input rejection and a loopback static preview. A clipboard substitute verifies the locator without changing the user's clipboard. The optional licensed pass loads the file offline. No test measures tactical accuracy or coach productivity.

## Phase 2A · A challenge to the follow policy

The owner approved Phase 2 after a Gemini review and a Codex cross-check. We kept the original zero-result screen. In the reviewer's synthetic three-action case the middle action moved by 1,000 ms. Preserving the interval missed the deadline. Moving the last action by just 301 ms satisfied the rule. This distinction became a separate policy and regression test.

Commit 766450b captured 15 failing tests, including tests for new features. Commit 6ffce03 implemented the timing policies and the offline contract. The first automated PyCharm debugger run suspended correctly but timed out after resume. We moved the conditional stop to the return statement and removed the breakpoint before continuing. The bundled PyDev debugger then showed min_shift, 1000 and 301 and the test finished successfully. This was an automated loopback session. The earlier interactive IDE evidence belongs to Phase 1.5.

We compared the Python temporal network with a separate JavaScript interval implementation on 1,152 synthetic scenarios in Node and offline Edge. All matched. The owner has yet to assess the new workflow with coaches. No human accuracy or time savings are claimed.

## Phase 1.5 update · 18 December 2026

The owner approved a Hybrid feasibility study. The earlier Phase 1 account below remains historical. We fixed the definition of a tight timing window before scanning. Across 551 candidate edges, none met all original demonstration gates. We preserved that negative result. A second, explicitly exploratory calculation asks how late the first action can move while the teammate holds position in time. The two questions have different answers.

- **18a96d4** froze the protocol and eleven failing synthetic tests. Stable CPython 3.14.11 reproduced eight assertion failures and three errors.
- **99d0b50** fixed the regressions. In PyCharm Community 2025.2.6.5 we selected Python 3.14, opened a source-only copy and ran Verify order under the debugger. The initial launch reported a missing SDK. After configuration, execution stopped at faultline.py line 125 with d = −20 and m = −80. On resume, the result was reversed. The same breakpoint then caught the zero-elimination test via card. The test passed and the process exited with code 0. The inspected faultline.py matched the workspace file by SHA-256. A separate loopback check using the bundled PyDev debugger initially timed out on that second hit. A conditional breakpoint made the standalone check repeatable.
- **a5ddfe0** added the timing network, three policies, exact exposure-controlled tests and historical lookups. Thirty-six tests passed with licensed inputs. A second replay reproduced the same aggregate input cache hash. Individual records, screenshots, debugging and test logs remain local.

No new coach labels or human usability results are claimed. A formal evaluation of the exploratory timing margin requires new data.

The remaining sections record the earlier research phase.

## The decision that changed

We started with tactical failure diagnosis. The consequential error was a team-name substring filter. It retrieved two distinct rosters from different competitions. The initial analysis crossed that boundary. A coverage audit exposed the mistake. We withdrew the pooled estimates, added a mixed-cohort rejection test and repeated the analysis separately. The owner also asked for broader regional coverage. The international sample showed why a team-specific model could run out of comparable series.

## Actual division of work

Three Codex research agents worked independently on competition rules, competing products and coaching practice. Their outputs are the three research documents in docs. The coordinating Codex session acquired the licensed files locally, wrote the parser, implemented the grouped permutation checks and built offline review pages. A separate Node implementation re-read the same event feeds to check the Python extraction. Both code paths use the same source.

The owner confirmed participant eligibility and authorized local processing, narrowed the work to VALORANT, supplied five audit questions attributed to Gemini and requested broader VCT coverage. At that stage, human tactical labels were still pending. Later the owner supplied a Gemini review of the Phase 1.5 source package. Gemini did not independently replay the licensed matches.

## JetBrains work

PyCharm Community 2025.2.6.5, official Windows archive verified against the JetBrains SHA-256 checksum. Four command-line inspection runs on source-only copies used inspections.xml. The first identified a possibly unbound supplement variable and two type warnings. We initialized the per-event join explicitly, refined the result dictionary, validated the round clock and cast collection at runtime, and moved the second report generation inside the branch where its paired observations are defined. The fourth report contained only spelling findings. The later contrast.py experiment was outside that final inspection snapshot. Python 3.15 skeleton generation raised a compatibility error involving sre_constants, limiting type coverage. We separately executed tests and independent replay.

~~~text
pycharm64.exe inspect <source-only-directory> inspections.xml <empty-output-directory> -v2
~~~

The four local report folders are review, review2, review3 and review4 under the temporary faultline-ide-1218 directory. The first out-of-process tool launch returned before report generation. We checked files after completion. No Junie, Air or JetBrains AI Assistant usage is claimed.

## Reproducibility

Local commit **be29c57** contains the pilot source and tests. Eleven Python tests passed with data present. The original Node pass covered 454 rounds and 6,854 team casts before cohort correction. The corrected two-pilot replay covered 374 rounds and 5,863 casts. Edge tested two pages at 390 and 1280 pixels. One holdout showed four short pairs against 3.83 expected after conditioning on both casts. We retained the counterexample and dropped the stronger tactical claim.

See [README](README.md) for current commands and [Validation V2](docs/en/VALIDATION_V2.md) for corrected denominators. The repository contains no licensed event files.

</details>
