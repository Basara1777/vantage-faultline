"""Local GRID adapter with a single-team Lotus pilot and a shared game reader."""
from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from typing import Any

LINEUP = sorted("fade neon omen viper vyse".split())


def instant(iso):
    stamp = datetime.fromisoformat(iso)
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    return stamp.astimezone(timezone.utc)


def time_ms(iso):
    stamp = instant(iso)
    return (stamp - datetime(1970, 1, 1, tzinfo=timezone.utc)) // datetime.resolution // 1000


def read_feed(path):
    from compression import zstd
    with zstd.open(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            yield json.loads(line)


def index(root, name):
    with (root / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def cohort(root):
    series = {s["series_id"]: s for s in index(root, "val/series.csv")}
    games = [g for g in index(root, "meta/games.csv") if g["title"] == "val"
             and g["map"] == "lotus" and g["finished"] == g["session_valid"] == "True"
             and "Cloud9 GC" in (g["team1_name"], g["team2_name"])
             and series[g["series_id"]]["event"].split(" - ")[0] == "Game Changers NA"]
    players = {}
    for p in index(root, "meta/rosters.csv"):
        if p["title"] == "val" and p["participation_status"] == "active":
            key = p["series_id"], p["session"], p["game_id"]
            players.setdefault(key, []).append(p)
    selected = []
    for g in sorted(games, key=lambda row: time_ms(row["started_at"])):
        sid = g["series_id"]
        roster = players[sid, g["session"], g["game_id"]]
        tid = g["team1_id"] if g["team1_name"] == "Cloud9 GC" else g["team2_id"]
        team = [p for p in roster if p["team_id"] == tid and p["team_name"] == "Cloud9 GC"]
        if sorted(p["character_name"] for p in team) == LINEUP:
            if len(roster) != 10 or len({p["player_id"] for p in roster}) != 10:
                raise ValueError("Ambiguous roster")
            selected.append((series[sid], g, team))
    if len({t[0]["team_id"] for _, _, t in selected}) != 1:
        raise ValueError("Cohort changed. Revalidate the fixed split.")
    return selected


def boundary(r):
    return min(20000, r["end"], r["first_loss"] if r["first_loss"] is not None else 20000)


def one_game(root, series, game, team, audit, streams=None):
    sid, gid = series["series_id"], game["game_id"]
    tid = team[0]["team_id"]
    agents = {p["player_id"]: p["character_name"] for p in team}
    linked, extra = {}, []
    for row in streams[0] if streams else read_feed(root / series["ability_supplement"]):
        audit["supplement"] += 1
        if not row["in_grid"]:
            audit["supplement_only"] += 1
            if row["game_id"] == gid and row["player_id"] in agents:
                extra.append(time_ms(row["occurred_at"]))
            continue
        if row["grid_event_id"] in linked:
            raise ValueError("Ambiguous supplement join")
        linked[row["grid_event_id"]] = row
        audit["quality_" + row["quality"]] += 1
    rounds = []
    session = prev = 0
    current: dict[str, Any] | None = None
    seen = set()
    for envelope in streams[1] if streams else read_feed(root / series["file"]):
        ts = time_ms(envelope["occurredAt"])
        seq = envelope["sequenceNumber"]
        if any(e["type"] == "grid-started-feed" for e in envelope["events"]):
            session += 1
            seen.clear()
            prev = 0
            current = None
            audit["sessions"] += 1
        if seq != prev + 1 or envelope["seriesId"] != sid:
            raise ValueError("Discontinuous or wrong feed")
        prev = seq
        audit["envelopes"] += 1
        for e in envelope["events"]:
            typ = e["type"]
            audit["events"] += 1
            if e["id"] in seen:
                raise ValueError("Duplicate event")
            seen.add(e["id"])
            if str(session) != game["session"]:
                continue
            a, b = e["actor"]["id"], e["target"]["id"]
            meta = None
            if typ == "player-used-ability":
                audit["casts"] += 1
                meta = linked.pop(e["id"], None)
                if meta is None:
                    audit["unmatched"] += 1
                elif (meta["player_id"], meta["ability"], instant(meta["occurred_at"]), meta["series_id"]) != (
                        a, b, instant(envelope["occurredAt"]), sid):
                    audit["join_conflicts"] += 1
                    meta = None
                else:
                    audit["matched"] += 1
            if "-!" in typ:
                audit["undo"] += 1
                if current or typ not in {"game-!set-gameClock", "round-!started-freezetime",
                                           "game-!started-round", "game-!started-gameClock",
                                           "series-!started-game"} or (typ == "series-!started-game"
                                                                       and b == gid and rounds):
                    raise ValueError("Rollback requires explicit replay")
            if typ == "round-ended-freezetime":
                if not e["includesFullState"] or current:
                    raise ValueError("Invalid boundary")
                active = next((g for g in e["seriesState"]["games"]
                               if g["id"] == gid and not g["finished"] and g["started"]), None)
                if not active:
                    continue
                segment = active["segments"][-1]
                us = next(t for t in segment["teams"] if t["id"] == tid)
                load = sorted(active["teams"], key=lambda t: t["id"] != tid)
                current = dict(series=sid, game=gid, session=session, patch=game["patch"],
                               team=tid, team_name=team[0]["team_name"], map=game["map"],
                               competition=series["event"].split(" - ")[0],
                               lineup=sorted(agents.values()), roster=sorted(agents),
                               roles=sorted(agents.items()), damage=[], deaths=[], faults=[],
                               date=game["started_at"], number=segment["sequenceNumber"],
                               side=us["side"], start=ts, anchor=e["id"], casts=[],
                               gear=[t["loadoutValue"] for t in load], first_loss=None, dirty=False)
            elif current:
                start = current["start"]
                if not isinstance(start, int):
                    raise ValueError("Invalid freeze boundary")
                dt = ts - start
                if typ == "team-won-round":
                    current.update(win=a == tid, end=dt, result=e["id"])
                    rounds.append(current)
                    current = None
                elif typ in {"player-killed-player", "player-selfkilled-player", "player-teamkilled-player"}:
                    if b in agents:
                        current["deaths"].append(dict(ms=dt, player_id=b, id=e["id"]))
                    if current["first_loss"] is None:
                        current["first_loss"] = dt
                elif typ == "player-damaged-player" and b in agents and a not in agents:
                    current["damage"].append(dict(ms=dt, player_id=b, id=e["id"]))
                elif typ == "player-used-ability" and a in agents:
                    audit["team_live"] += 1
                    if not meta or meta["game_id"] != gid or not b or dt < 0:
                        current["faults"].append(dt)
                        continue
                    pos = meta["interpolated"] if meta["quality"] == "ok" else None
                    history = current["casts"]
                    if not isinstance(history, list):
                        raise ValueError("Missing cast sequence")
                    history.append(dict(id=e["id"], seq=seq, ms=dt, agent=agents[a], player_id=a,
                                                 ability=b, quality=meta["quality"],
                                                 position=pos["position"] if pos else None,
                                                 view=pos["view"] if pos else None))
    orphans = [time_ms(c["occurred_at"]) for c in linked.values()
               if c["game_id"] == gid and c["player_id"] in agents]
    audit["orphan"] += len(orphans)
    want = int(game["team1_score"]) + int(game["team2_score"])
    wins = int(game["team1_score"] if tid == game["team1_id"] else game["team2_score"])
    if ([r["number"] for r in rounds] != list(range(1, want + 1))
            or sum(r["win"] for r in rounds) != wins or current):
        raise ValueError("Round results differ from official index")
    for r in rounds:
        for name, records in [("extra", extra), ("orphan", orphans)]:
            if any(0 <= t - r["start"] < boundary(r) for t in records):
                audit[name + "_openings"] += 1
                r["dirty"] = True
        if any(dt < boundary(r) for dt in r["faults"]):
            r["dirty"] = True
        if r["end"] <= 0 or any(c["ms"] > r["end"] for c in r["casts"]):
            r["dirty"] = True
        if not r["dirty"]:
            for c in r["casts"]:
                if 0 <= c["ms"] < boundary(r):
                    audit["valid_window_casts"] += 1
                    audit["window_quality_" + c["quality"]] += 1
    return rounds


def extract(root):
    root = Path(root).resolve()
    audit = Counter()
    rounds = []
    files = ["val/series.csv", "meta/games.csv", "meta/rosters.csv"]
    for series, g, team in cohort(root):
        files.extend([series["file"], series["ability_supplement"]])
        rounds.extend(one_game(root, series, g, team, audit))
    hashes = {f: hashlib.sha256((root / f).read_bytes()).hexdigest() for f in files}
    audit.update(rounds=len(rounds), excluded=sum(r["dirty"] for r in rounds))
    return dict(scope="GC-NA-v2", audit=audit, hashes=hashes, rounds=rounds)
