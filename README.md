# VANTAGE — FAULTLINE

**An offline VALORANT scouting workspace for coaches** · Cloud9 × JetBrains Sky’s The Limit · Tactical Scouting

[Launch demo](https://basara1777.github.io/vantage-faultline/) · [Watch 2:50](https://www.youtube.com/watch?v=-ejRvO4s6HY) · [English evidence guide](docs/en/README.md) · [AI workflow and PyCharm](AI_SHOWCASE.md)

How long can a teammate wait and still complete an opening on time? FAULTLINE compares four responses to a delayed cast. It connects the proposed timing to observed rounds with similar gaps and shows when the evidence runs out.

## Open the demo

Open the [hosted demo](https://basara1777.github.io/vantage-faultline/) or download [web/index.html](web/index.html) and open the saved file in a modern browser. Everything required to run the three invented cases is embedded. No login, server, package installation or network connection is needed. The matching [synthetic snapshot](web/synthetic.2.0.json) is available for import testing.

**Start with Scout Brief.** On Cloud9's Lotus attack, Arc Rose followed Haunt within five seconds in 12 of 13 complete windows. Which opening would you check on video? Start with the exception. The two later VCT Americas series produced 4/4 and 8/9 pairs. The conditional test had p = 0.00617 and BH q = 0.9692. The evidence leaves the dependency unconfirmed.

Select **+1 s test** to read a separate scheduling exercise on 11 eligible baselines under a 15 s deadline. These are [published aggregate results](docs/en/VALIDATION_V2.md). No match events are embedded. Select **Open synthetic demo** to start an independent three-cast scenario. The synthetic rounds have no correspondence to the Cloud9 series.

| Case | Try this | What to check |
|---|---|---|
| Signal / Cascade | Start at Round 01. Delay Veil by 1,000 ms. Select Fixed, Rigid Follow and Min-Shift. | The first two schedules conflict. Moving Dash by 301 ms preserves the minimum 1 ms gap. Click the budget number and compare 3,000 with 3,001 ms. |
| Echo / Crosswind | Open Heatmap Illusion and switch to Within-Series Shifted Control. | Five pairs out of ten become zero while both players’ cast origin distributions remain identical. The exact conditional p-value uses the original paired sample. |
| Drift / Terrace | Open Follow-Up Evidence, then inspect Round 03 in Stress Test. | An early elimination shortens observation. No follow-up was observed before the cutoff. |

In **Stress Test**, press Play or scrub by millisecond. Switch between Observed and Proposed to replay either schedule on the network or the static 10 m origin grid. The verdict and comparison below always evaluate the proposal. A missing origin leaves the marker off the grid. The glyphs identify actions. The replay cannot reconstruct movement, projectiles or effects.

**Coach brief** opens a printable review from Scout Brief or Stress Test. The latter includes active windows, original evidence, the selected comparison and a saved pair review. Use Print / Save PDF with a local destination. Keep licensed PDFs and notes on the authorized device. The examples fit one A4 page. Longer notes may add pages.

Select the case title to search by team, map or skill. The left round is the baseline. The right round is a match within 250 ms **on every adjacent gap**, or a comparison if no match exists. The VOD pointer includes a case-local series number, round and time since freeze end. It cannot identify the broadcast timestamp on its own. Coach reviews stay in memory for the current tab. Export them before refreshing. Keep notes containing licensed references private.

## Read the evidence

- The top counts, curves, exact tests and shifted control describe the frozen first two actions. Hits count timing pairs within a complete five-second opportunity. An early follow-up can enter the all-trigger curve even if the full window was unavailable.
- Editing a rule, policy or delay enters What-If Mode. The engine recomputes the eligible baseline set, timing constraints and nearby examples. The original statistical evidence stays frozen. Unknown indicates insufficient observation. Fixed slack and adaptive maximum delay apply to the perturbed action. Minimum shift is a separate calculation for the last action under Min-Shift.
- Opponent rules are scouting hypotheses. A coach must confirm own-team requirements separately. The displayed origin is the caster’s position. The analysis makes no claim about ability effects, intent, causal impact or round outcomes.
- The initial screen produced **zero qualifying demonstration pairs**. The alternative lead-delay measure remains exploratory. See the [criteria and results](docs/en/VALIDATION_V2.md) and [two timing margins](docs/en/METHODOLOGY.md). Interactive traces are synthetic. The [coach study](docs/en/COACH_PILOT.md) is pending.

## Build, verify and host

The build combines [the tested timing engine](timing_engine.mjs), the source files in [ui](ui), the frozen [JSON Schema](faultline-2.0.schema.json), the published aggregate text and the output of `contract.synthetic()` into a single native module in HTML. It checks the schema digest and never reads a licensed snapshot. There is no external CDN. Deploy only the contents of **web/** as static files on GitHub Pages or Vercel over HTTPS. Use a dedicated static site with no injected analytics. To preview locally run `python -m http.server 8080 --bind 127.0.0.1 --directory web` and open `http://127.0.0.1:8080/`.

Stable CPython 3.14 (tested on 3.14.11) with standard-library Zstandard, Node 24 for an independent cross-check, PowerShell and curl for selective download. Core analysis uses the standard library. The release check uses jsonschema. Run commands at the repository root. Browser checks use Playwright and Edge.

### Synthetic verification without GRID access

~~~powershell
$py = "$HOME\AppData\Local\Programs\Python\Python314\python.exe"
& $py -m venv .private/verify
$qa = ".private/verify/Scripts/python.exe"
& $qa -m pip install jsonschema==4.25.1
& $qa -m unittest -v
& $qa contract.py
& $qa build_web.py
& $qa parity.py
node check_engine.cjs
# Optional browser checks require installed Microsoft Edge and Playwright
npm install --prefix .private/browser --no-save playwright
$env:NODE_PATH = (Resolve-Path .private/browser/node_modules).Path
node check_engine.cjs --edge
node check_workbench.cjs
~~~

The [JSON Schema](faultline-2.0.schema.json) describes the 2.0.0 snapshot. Synthetic examples exercise the three-action recovery, marginal heatmap control and weak or censored evidence. For the synthetic PyCharm debugger check run `debug_verify.py <PyCharm-directory> --stress` with Python 3.14.

### Local licensed run

Read the [official license](https://github.com/cloud9esports/stl-hackathon-2026-grid-starter/blob/main/LICENSE.md) first. Only eligible registered participants during the licensed period may fetch and process these files. Use a fresh directory outside the repository. Keep local/ private. No licensed records are included. Use a trusted offline copy of web/index.html. In Load Local Snapshot select local/licensed_local.2.0.json. The 32 MiB import limit accommodates the current export. FileReader, schema checks, SHA-256 rule verification and cross-field checks run in the browser. A rule digest cannot authenticate a file. Only load snapshots you trust. This repository provides no license to distribute GRID data.

~~~powershell
$py = "$HOME\AppData\Local\Programs\Python\Python314\python.exe"
$root = "$HOME\AppData\Local\Temp\faultline-grid-1218"
./fetch.ps1 -Root $root -Licensed
& $py run.py --root $root
& $py replicate.py $root
& $py ingest.py $root
& $py validate_v2.py
foreach ($case in 'haunt','wolves','pearl','lotus') {
    & $py review_cases.py $case --shift 1000 --tolerance 250
}
& $py -m unittest -v
node verify.cjs $root
& $qa contract.py --local
& $qa phase2_gate.py
# Optional with Playwright on NODE_PATH
node check_ui.cjs
node check_workbench.cjs --local --shots
~~~

**local/validation_v2.json** contains the exact tests, both time-to-follow curves, rules and local traces. **local/review_*.json** links simulated gaps to observed counterexamples. **local/licensed_local.2.0.json** is for offline use only. The two HTML files generated by run.py and replicate.py are legacy Phase 1 views with the original first-cast statistic. Never share these files. If a prior local/phase15 snapshot exists the gate also compares the original populations and screening results. A clean checkout skips the licensed test automatically.

To reproduce the debugger check, run debug_verify.py with the PyCharm Community 2025.2.6.5 installation directory. The driver connects only over loopback and asserts the suspended frame contents before resuming. The interactive PyCharm session was performed separately.

The generic select function in international.py accepts event text, team ID, map and lineup. Named reports are frozen research examples. Only the listed cohorts have been audited. Changing the cohort requires a fresh analysis and narrative check.

## Project evidence and license

[AI workflow and JetBrains evidence](AI_SHOWCASE.md) · [Data audit](docs/en/DATA_AUDIT.md) · [Methodology](docs/en/METHODOLOGY.md) · [Validation](docs/en/VALIDATION_V2.md) · [Architecture and contract](docs/en/ARCHITECTURE.md). Earlier internal research notes are in Chinese.

Original code, documentation and synthetic examples are available under the [MIT License](LICENSE). The MIT grant excludes third-party match data, restricted derivatives, logos and trademarks. VALORANT is a trademark of Riot Games. This independent project is not endorsed by Riot Games.
