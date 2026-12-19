"""Corpus counts from metadata; interaction and timing checks on selected feeds."""
import sys
from collections import Counter, defaultdict
from statistics import median, quantiles
import json
from pathlib import Path

from grid import index, cohort, read_feed, time_ms


def population(root):
    events = {s["series_id"]: s["event"].split(" - ")[0] for s in index(root, "val/series.csv")}
    games = [g for g in index(root, "meta/games.csv") if g["title"] == "val"
             and g["finished"] == g["session_valid"] == "True"]
    total = Counter()
    focus = Counter()
    for g in games:
        n = int(g["team1_score"]) + int(g["team2_score"])
        for t in ("team1", "team2"):
            total[g[t + "_id"], g["map"]] += n
            if g[t + "_name"] in {"Cloud9", "Cloud9 GC"} and g["map"] == "lotus":
                focus[(g[t + "_name"], g[t + "_id"])] += n
    return dict(events=Counter(events.values()), maps=Counter(g["map"] for g in games),
                patches=Counter(g["patch"] for g in games), games=len(games),
                focus=[dict(team=k[0],rounds=n) for k,n in sorted(focus.items())],
                team_maps=len(total), rounds=sum(total.values()) // 2,
                quartiles=quantiles(total.values(), n=4, method="inclusive"),
                ge100=sum(v >= 100 for v in total.values()))


def interactions(root):
    counts = Counter()
    types = Counter()
    gaps = defaultdict(list)
    sources = Counter()
    keys = set()
    for series, _, _ in cohort(root):
        for c in read_feed(root / series["ability_supplement"]):
            if c["frame_before"] and c["frame_after"] and c["quality"] == "ok":
                gaps[series["event"].split(" - ")[0]].append(
                    c["frame_after"]["offset_ms"] - c["frame_before"]["offset_ms"])
        live = False
        kills = []
        for packet in read_feed(root / series["file"]):
            ts = time_ms(packet["occurredAt"])
            serialized = json.dumps(packet, separators=(",", ":")).lower()
            for key in ('"blind', '"flashassist', '"destroyed"', '"statuseffects":[{', '"structuresdestroyed":1'):
                counts["packets_" + key] += int(key in serialized)
            abilities = 0
            for e in packet["events"]:
                typ = e["type"]
                types[typ] += 1
                a, b = e["actor"], e["target"]
                if typ == "round-ended-freezetime":
                    live, kills = True, []
                if typ == "team-won-round":
                    live = False
                if typ == "player-killed-player" and live:
                    counts["live_kills"] += 1
                    team = (a["state"] or {}).get("teamId")
                    victim_team = (b["state"] or {}).get("teamId")
                    if team and victim_team and team != victim_team:
                        counts["linked_kills"] += 1
                        candidates = [ts - t for t, killer, victim, vt in kills
                                      if killer == b["id"] and team == vt and a["id"] != victim and t < ts]
                        for w in (2000, 3000, 5000):
                            if candidates and min(candidates) <= w:
                                counts["responses_" + str(w)] += 1
                        kills.append((ts, a["id"], b["id"], victim_team))
                    for g in (e["seriesStateDelta"] or {}).get("games", []):
                        for t in g.get("teams", []):
                            for p in t.get("players", []):
                                counts["assist_increments"] += p.get("killAssistsGiven", 0) or 0
                if typ == "player-damaged-player":
                    delta = a["stateDelta"].get("game", {})
                    for source in delta.get("damageDealtSources", []):
                        sources[source["source"]["name"]] += 1
                    counts["with_damage"] += int(bool(delta.get("damageDealtSources")))
                if typ == "player-used-ability":
                    abilities += 1
                    counts["cast_xy"] += int(bool(a["state"]["game"].get("position")))
                    counts["cast_subsecond"] += int(ts % 1000 != 0)
                    counts["clock_int"] += any(isinstance(g.get("clock", {}).get("currentSeconds"), int)
                                               for g in e["seriesState"]["games"])
                if e["includesFullState"] and e.get("seriesState"):
                    for g in e["seriesState"].get("games", []):
                        for t in g["teams"]:
                            for p in t["players"]:
                                keys.update(p)
                                if p.get("killAssistsGiven"):
                                    counts["full_assists_seen"] = 1
            counts["extra_cast_same_packet"] += max(0, abilities - 1)
    return dict(counts=counts, types=types, frame_ms={k: [len(v), median(v)] for k, v in gaps.items()},
                player_keys=sorted(keys), damage_sources=sources)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    result = dict(population=population(folder), sample=interactions(folder))
    Path("local").mkdir(exist_ok=True)
    Path("local/audit.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result))
