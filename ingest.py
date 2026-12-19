"""One decompression per series, two independent team views per valid game."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys

from grid import index, one_game, read_feed
from international import select, event_matches

EVENTS = {"round-ended-freezetime", "team-won-round", "grid-started-feed",
          "player-used-ability", "player-damaged-player", "player-killed-player",
          "player-selfkilled-player", "player-teamkilled-player"}


def series_rows(jobs):
    root, series, _, _ = jobs[0]
    stream = []
    seen = set()
    for packet in read_feed(root / series["file"]):
        kept = []
        for e in packet["events"]:
            if e["type"] == "grid-started-feed":
                seen.clear()
            if e["id"] in seen:
                raise ValueError("Duplicate event")
            seen.add(e["id"])
            if e["type"] not in EVENTS and "-!" not in e["type"]:
                continue
            item = dict(id=e["id"], type=e["type"], actor={"id":e["actor"]["id"]},
                        target={"id":e["target"]["id"]})
            if e["type"] == "round-ended-freezetime":
                item.update(includesFullState=e["includesFullState"], seriesState=e["seriesState"])
            kept.append(item)
        packet["events"] = kept
        stream.append(packet)
    streams = list(read_feed(root / series["ability_supplement"])), stream
    rows = []
    failures = Counter()
    for i in range(0, len(jobs), 2):
        try:
            pair = [one_game(*job, Counter(), streams) for job in jobs[i:i+2]]
        except ValueError as exc:
            failures[str(exc)] += 1
            continue
        if len(pair) != 2 or len(pair[0]) != len(pair[1]) or any(
                a["team"] == b["team"] or a["win"] == b["win"] or a["game"] != b["game"]
                for a, b in zip(*pair)):
            raise ValueError("Team view disagreement")
        rows.extend(pair[0] + pair[1])
    return rows, failures


def main(root):
    all_rows = []
    report = {}
    for event in ["VCT Americas", "Masters Toronto"]:
        series = [s for s in index(root,"val/series.csv") if event_matches(s["event"], event)]
        if not all((root/s[k]).is_file() for s in series for k in ("file","ability_supplement")):
            raise ValueError("Missing files. Run fetch.ps1 first.")
        jobs = defaultdict(list)
        for job in select(root,event):
            jobs[job[1]["series_id"]].append(job)
        # Invalid sessions still get a full decompression / syntax check, never a score.
        for s in series:
            if s["series_id"] not in jobs:
                for field in ("file", "ability_supplement"):
                    for _ in read_feed(root / s[field]):
                        pass
        failures = Counter()
        rows = []
        with ProcessPoolExecutor(max_workers=6) as pool:
            for batch, reasons in pool.map(series_rows,jobs.values()):
                failures.update(reasons)
                rows.extend(batch)
        report[event] = dict(index=len(series), valid_series=len(jobs),
            indexed_games=sum(map(len,jobs.values()))//2,
            indexed_rounds=sum(int(g["team1_score"])+int(g["team2_score"])
                               for tasks in jobs.values() for _,_,g,_ in tasks[::2]),
            games=len({(r["series"],r["game"],r["session"]) for r in rows}),
            series=len({r["series"] for r in rows}), rounds=len(rows)//2,
            excluded=failures, dirty_team_rounds=sum(r["dirty"] for r in rows))
        print(event, report[event],flush=True)
        all_rows.extend(rows)
    Path("local").mkdir(exist_ok=True)
    Path("local/v2.json").write_text(json.dumps(dict(report=report,rounds=all_rows)),encoding="utf8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
