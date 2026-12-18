# VANTAGE — FAULTLINE

**VALORANT · Phase 1 research prototype · PIVOT**

Review the timing of two teammates’ opening abilities. Trace both a repeated sequence and its counterexamples to local events. This is an offline pilot. It provides no live guidance, causal diagnosis or win prediction.

## Reproduce locally

Python 3.14+ with standard-library Zstandard, Node 24 for an independent cross-check, PowerShell and curl for selective download. No model, API key or package install is needed for analysis. Run commands at the repository root. The optional browser test uses Playwright and Edge.

Read the [official license](https://github.com/cloud9esports/stl-hackathon-2026-grid-starter/blob/main/LICENSE.md) first. Only eligible registered participants during the licensed period may fetch and process these files. Use a fresh directory outside the repository. Keep local/ private. No data is included.

~~~powershell
$py = (Get-Command python).Source
# On the pilot machine use the explicit path below instead of the Windows Store alias.
$py = "$HOME\AppData\Local\Programs\Python\Python315\python.exe"
$root = "$HOME\AppData\Local\Temp\faultline-grid-1218"
./fetch.ps1 -Root $root -Licensed
& $py run.py --root $root
& $py replicate.py $root
& $py international.py $root
& $py audit_val.py $root
& $py contrast.py
& $py -m unittest -v
node verify.cjs $root
# Optional with Playwright on NODE_PATH
node check_ui.cjs
~~~

Open **local/pearl.html** for Sentinels and **local/review.html** for the separate Game Changers case. Select the order filter or expand a trace to see relative times, match identifiers and source pointers. No footage is bundled. The template review.html in the repository root requires generation. Use run.py --cached only after a successful extraction from this revision. Without a license, run the synthetic unit tests alone. The data-dependent test skips automatically.

The generic select function in international.py accepts event text, team ID, map and lineup. Named reports are frozen research examples. Only the listed cohorts have been audited. Changing the cohort requires a fresh analysis and narrative check.

## Internal review

[研究与决策](docs/PRD.md) · [五问与数据字典](docs/DATA_AUDIT.md) · [跨赛区覆盖](docs/COVERAGE.md) · [案例与复算](docs/VALIDATION.md) · [方法](docs/METHODOLOGY.md) · [架构](docs/ARCHITECTURE.md) · [规则](docs/COMPETITION_ANALYSIS.md) · [竞品](docs/COMPETITIVE_RESEARCH.md) · [教练需求](docs/COACH_RESEARCH.md) · [路线](docs/ROADMAP.md) · [风险](docs/RISK_REGISTER.md) · [AI workflow](AI_SHOWCASE.md) · [Gemini](docs/GEMINI_REVIEW.md)

Internal research only. No public release or open-source license has been issued. Obtain the owner's approval before publication. VALORANT is a trademark of Riot Games. This project is independent of Riot Games.
