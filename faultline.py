"""Opening-pair screening and falsification. No network, no trained model."""
from collections import Counter, defaultdict
from itertools import permutations
from random import Random
from statistics import median
from grid import boundary


def opening(r):
    limit = boundary(r)
    events = {}
    if not r["dirty"]:
        for c in sorted(r["casts"], key=lambda x: x["ms"]):
            if 0 <= c["ms"] < limit:
                events.setdefault(c["ability"], c)
    return events


def identity(r):
    return (r["team"], r["competition"], r["map"], tuple(r["lineup"]), tuple(r["roster"]),
            tuple(sorted(tuple(pair) for pair in r["roles"])))


def guard(rounds):
    if len({identity(r) for r in rounds}) > 1:
        raise ValueError("Mixed team, circuit, map, lineup or roster")
    patches = {}
    for r in rounds:
        if patches.setdefault(r["series"], r.get("patch")) != r.get("patch"):
            raise ValueError("Patch changed inside a series")


def split(rounds, cut=4, *, allow_patch_transfer=False):
    guard(rounds)
    if not allow_patch_transfer and len({r.get("patch") for r in rounds}) > 1:
        raise ValueError("Explicit patch transfer required")
    groups = list(dict.fromkeys(r["series"] for r in rounds))
    if not 0 < cut < len(groups):
        raise ValueError("Not enough series")
    left = [r for r in rounds if r["series"] in groups[:cut]]
    right = [r for r in rounds if r["series"] not in groups[:cut]]
    if max(r["start"] for r in left) >= min(r["start"] for r in right):
        raise ValueError("Series overlap")
    return left, right


def observations(rounds, key):
    guard(rounds)
    side, a, b = key
    rows = []
    owners = {a:set(), b:set()}
    agents = {a:set(), b:set()}
    for r in rounds:
        if r["side"] != side or r["dirty"]:
            continue
        casts = opening(r)
        x, y = casts.get(a), casts.get(b)
        for c in r["casts"]:
            if c["ability"] in owners and 0 <= c["ms"] < boundary(r):
                owners[c["ability"]].add(c["player_id"])
                agents[c["ability"]].add(c["agent"])
        rows.append((r, x, y))
    if (a == b or owners[a] & owners[b] or agents[a] & agents[b]
            or any(len(pool)>1 or not all(pool) for pool in owners.values())):
        raise ValueError("Expected distinct players and agents across rounds")
    return rows


def delay(x, y):
    return y["ms"] - x["ms"] if x and y else None


def hit(d, window=5000):
    return d is not None and 0 < d <= window


def blocks(rows, matched=False, economy=False):
    grouped = defaultdict(list)
    for r, x, y in rows:
        if matched and not (x and y):
            continue
        group = (r["series"], tuple(v >= 20000 for v in r["gear"]) if economy else ())
        grouped[group].append((x, y))
    return list(grouped.values())


def expectation(groups, w=5000):
    return sum(sum(hit(delay(x, y), w) for x, _ in g for _, y in g) / len(g) for g in groups)


def screen(train):
    guard(train)
    support = defaultdict(Counter)
    for r in train:
        casts = opening(r)
        for a, b in permutations(casts, 2):
            if casts[a]["agent"] != casts[b]["agent"] and hit(delay(casts[a], casts[b])):
                support[r["side"], a, b][r["series"]] += 1
    scores = []
    for key, counts in support.items():
        n = sum(counts.values())
        if n >= 10 and len(counts) >= 4:
            rows = observations(train, key)
            expected = expectation(blocks(rows))
            scores.append((n - expected, n, key, len(counts)))
    return sorted(scores, reverse=True)


def permutation(rows, matched=False, economy=False, draws=9999):
    groups = blocks(rows, matched, economy)
    obs = sum(hit(delay(x, y)) for g in groups for x, y in g)
    rng = Random(318)
    exceed = 0
    for _ in range(draws):
        n = 0
        for g in groups:
            follow = [y for _, y in g]
            rng.shuffle(follow)
            n += sum(hit(delay(x, y)) for (x, _), y in zip(g, follow))
        exceed += n >= obs
    return round(expectation(groups), 3), (exceed + 1) / (draws + 1)


def baseline(rows):
    ds = [delay(x, y) for _, x, y in rows if x and y]
    if not ds:
        raise ValueError("No paired observations")
    ds = [d for d in ds if d > 0]
    if len(ds) < 10:
        return None, None, len(ds)
    m = median(ds)
    return m, median(abs(t - m) for t in ds), len(ds)


def classify(d, ref):
    m, mad, _ = ref
    if d is None:
        return "unpaired"
    if d == 0:
        return "tie"
    if d < 0:
        return "reversed"
    if m is None or mad is None:
        return "unknown"
    if abs(d - m) > max(1000, 3 * 1.4826 * mad):
        return "outlier"
    return "in band"


def summary(rows, ref):
    pairs = [delay(x, y) for _, x, y in rows]
    return dict(n=len(rows), anchors=sum(bool(x) for _, x, _ in rows),
                paired=sum(t is not None for t in pairs),
                support_series=len({r["series"] for r, x, y in rows if hit(delay(x, y))}),
                timing={w: [sum(hit(t, w) for t in pairs), round(expectation(blocks(rows), w), 2)]
                        for w in (3000, 5000, 8000)},
                flags=dict(Counter(classify(t, ref) for t in pairs)),
                wins=dict(Counter(classify(delay(x, y), ref) for r, x, y in rows if r["win"])))
