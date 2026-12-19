"""Validate both teams of indexed maps. Independent team / map / roster summaries."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations
import json
from pathlib import Path
import sys

from grid import index, one_game, time_ms
from faultline import opening, hit, delay, identity


def event_matches(name, event):
    if event == "Masters Toronto":
        return name == "VALORANT Masters - Masters Toronto"
    return name == event or name.partition(" - ")[0] == event


def select(root, event, team_id=None, map_name=None, lineup=None):
    series = {s["series_id"]: s for s in index(root, "val/series.csv") if event_matches(s["event"], event)}
    rosters = defaultdict(list)
    for p in index(root, "meta/rosters.csv"):
        if p["title"] == "val" and p["participation_status"] == "active":
            rosters[p["series_id"], p["session"], p["game_id"], p["team_id"]].append(p)
    valid = [g for g in index(root, "meta/games.csv")
             if g["title"] == "val" and g["finished"] == g["session_valid"] == "True"
             and g["series_id"] in series and (not map_name or g["map"] == map_name)]
    for game in sorted(valid, key=lambda g: time_ms(g["started_at"])):
        sid = game["series_id"]
        for tid in (game["team1_id"], game["team2_id"]):
            if team_id and tid != team_id:
                continue
            team = rosters[sid, game["session"], game["game_id"], tid]
            if len(team) != 5 or len(set(p["player_id"] for p in team)) != 5:
                raise ValueError("Roster is not unique")
            if not lineup or sorted(p["character_name"] for p in team) == sorted(lineup):
                yield root, series[sid], game, team


def worker(args):
    try:
        return one_game(*args, Counter()), None
    except ValueError as error:
        return [], str(error)


def overview(rounds):
    groups = defaultdict(list)
    for r in rounds:
        if not r["dirty"]:
            key = (*identity(r), r["side"], r["patch"])
            groups[key].append(r)
    out = []
    for key, rows in groups.items():
        freq = defaultdict(Counter)
        for r in rows:
            casts = opening(r)
            for a, b in permutations(casts, 2):
                if casts[a]["agent"] != casts[b]["agent"] and hit(delay(casts[a], casts[b])):
                    freq[a, b][r["series"]] += 1
        top = sorted([(sum(c.values()), len(c), a, b) for (a, b), c in freq.items()
                      if len(c) >= 2], reverse=True)
        out.append(dict(team=rows[0]["team_name"], key=key, n=len(rows),
                        series=len({r["series"] for r in rows}), top=top[:3]))
    return out


def main(root):
    jobs = list(select(root, "Masters Toronto"))
    with ProcessPoolExecutor(max_workers=5) as pool:
        audit = list(pool.map(worker, jobs))
    errors = Counter(err for _, err in audit if err)
    rounds = [r for i in range(0, len(audit), 2) if not any(err for _, err in audit[i:i+2])
              for rows, _ in audit[i:i+2] for r in rows]
    groups = overview(rounds)
    results = dict(series=len({r["series"] for r in rounds}), indexed=len(jobs)//2,
                   errors=errors, maps=len({(r["series"],r["game"]) for r in rounds}),
                   rounds=len(rounds)//2, teams=len({r["team"] for r in rounds}),
                   excluded_team_rounds=sum(r["dirty"] for r in rounds),
                   strata=len(groups), repeated=sum(bool(g["top"]) for g in groups),
                   depth=Counter(g["series"] for g in groups),
                   eligible=sum(g["series"] >= 5 for g in groups),
                   teams_with_repeat=len({g["key"][0] for g in groups if g["top"]}),
                   map_counts=Counter(job[2]["map"] for job in jobs[::2]),
                   names=sorted({r["team_name"] for r in rounds}))
    out = Path("local")
    out.mkdir(exist_ok=True)
    (out / "toronto.json").write_text(json.dumps(dict(results=results, groups=groups)), encoding="utf8")
    print(results)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
