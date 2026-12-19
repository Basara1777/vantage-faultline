"""Rotate full follow-up records within series. Marginal heatmaps must be identical."""
import json
from pathlib import Path
from collections import Counter
from faultline import blocks, split, screen, observations, delay, hit


def pixels(events):
    return Counter((e["ms"], e["position"]["x"], e["position"]["y"])
                   for e in events if e and e["position"])


def contrast(rows):
    hits = Counter()
    for g in blocks(rows):
        ys = [y for x, y in g]
        shifted = ys[1:] + ys[:1]
        if pixels(ys) != pixels(shifted):
            raise ValueError("Changed marginal observations")
        for (x, y), z in zip(g, shifted):
            hits["observed"] += hit(delay(x, y))
            hits["rotated"] += hit(delay(x, z))
    return dict(hits)


if __name__ == "__main__":
    for name, cut in (("cache", 4), ("replication", 6)):
        data = json.loads(Path("local", name + ".json").read_text(encoding="utf8"))
        rows = [r for r in data["rounds"] if name != "cache" or r["competition"] == "Game Changers NA"]
        train, test = split(rows, cut, allow_patch_transfer=True)
        key = screen(train)[0][2]
        print(name, [contrast(observations(group, key)) for group in (train, test)])
