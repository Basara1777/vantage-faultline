"""Preselected deepest VCT Americas team/map/composition. Never pool clubs."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from grid import one_game
from international import select
from faultline import split, screen, observations, baseline, summary, permutation, delay
from run import card


def review(result, pairs):
    template = Path(__file__).with_name("review.html").read_text(encoding="utf8")
    header = template.split("<p>Cloud9 GC")[0]
    rows = sorted([row for row in pairs if row[1] and row[2]], key=lambda row: delay(*row[1:]))
    cards = "".join(card(row, result["ref"], False) for row in rows)
    test = result["test"]
    median = result["ref"][0]
    reference = f"+{median/1000:.3f}s" if median else "unknown"
    if result["key"] != ("attacker", "stealth-drone", "nebula-dissipate"):
        raise ValueError("Revisit the case interpretation")
    return header + f"""
    <p>Sentinels / Pearl / Attack / VCT Americas · Four later series</p>
    <h1>Is the drone a reliable cue?</h1>
    <section><strong><b>Tejo · Stealth Drone</b> → <span class="amber">Astra · Nebula / Dissipate</span></strong>
    <p>First casts before 20s and before the first elimination. Timing link only.
    The Astra label cannot identify a specific smoke effect or its destination.</p>
    <strong>{test["timing"][5000][0]} / {test["n"]}</strong> attacks had this order within five seconds.
    <p>With the drone observed in {test["anchors"]} attacks, only four had this follow-up inside five seconds.
    Across all attacks, shuffling gives {result["shuffle"][0]:.2f} expected hits.
    Among the {len(rows)} paired attacks, shuffling gives {result["paired"][0]:.2f}.
    Avoid treating the drone alone as a trigger. Compare the long gap with the quick pairs on video.</p>
    <p>Earlier baseline · {result["ref"][2]} forward pairs · median {reference}.
    Unpaired openings are unclassified.</p></section>
    <h2>Paired openings · shortest gap first</h2><main>{cards}</main>
    <p>Local evidence only. Review the video before interpreting a timing difference.</p></body></html>"""


def replicate(root):
    groups = defaultdict(list)
    for job in select(root, "VCT Americas"):
        _, _, g, t = job
        key = (t[0]["team_id"], g["map"], tuple(sorted((p["player_id"], p["character_name"]) for p in t)))
        groups[key].append(job)
    jobs = max(groups.values(), key=len)
    rounds = []
    for job in jobs:
        rounds.extend(one_game(*job, Counter()))
    fit, held = split(rounds, 6, allow_patch_transfer=True)
    ranking = screen(fit)
    result = dict(series=len(jobs), split=[len(fit), len(held)], candidates=len(ranking),
                  patches=[Counter(r["patch"] for r in rows) for rows in (fit,held)],
                  exclusions=sum(r["dirty"] for r in rounds))
    local = Path("local")
    local.mkdir(exist_ok=True)
    if ranking:
        key = ranking[0][2]
        a, b = observations(fit, key), observations(held, key)
        ref = baseline(a)
        result.update(key=key, ref=ref, train=summary(a, ref), test=summary(b, ref),
                      shuffle=permutation(b), paired=permutation(b, matched=True),
                      economy=permutation(b, economy=True))
        (local / "pearl.html").write_text(review(result, b), encoding="utf8")
    (local / "replication.json").write_text(json.dumps(dict(result=result, rounds=rounds)), encoding="utf8")
    print(result)


if __name__ == "__main__":
    replicate(Path(sys.argv[1]))
