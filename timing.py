"""Complete opportunity, time to follow-up and exact exposure-aware randomization."""
from collections import Counter, defaultdict
from functools import lru_cache
from math import floor
from grid import boundary
from faultline import guard

WINDOW = 5000


def origin(cast):
    """Origin Zone, static 10 m cells in the map's signed XY coordinate system."""
    if not cast or cast.get("quality") != "ok" or not cast.get("position"):
        return None
    return tuple(floor(cast["position"][axis] / 1000) for axis in ("x", "y"))


def casts(r, skill):
    return sorted((c for c in r["casts"] if c["ability"] == skill
                   and 0 <= c["ms"] < boundary(r)), key=lambda c:c["ms"])


def nearest(a, followers):
    if not a:
        return None
    # Keep an earlier charge as diagnostic evidence only if no positive follow exists.
    later = [b for b in followers if b["ms"] > a["ms"]]
    return min(later, key=lambda c:c["ms"]) if later else max(
        followers, key=lambda c:c["ms"], default=None)


def trials(rounds, key):
    guard(rounds)
    side, first, second = key
    if first == second:
        raise ValueError("Distinct actions required")
    owners = [set(),set()]
    result = []
    for r in rounds:
        if r["dirty"] or r["side"] != side:
            continue
        aa, bb = casts(r,first), casts(r,second)
        for pool, events in zip(owners, [aa,bb]):
            pool.update(c["player_id"] for c in events)
        x = aa[0] if aa else None
        y = nearest(x,bb)
        t = x["ms"] if x else None
        gap = y["ms"] - t if y else None
        limit = boundary(r)
        full = x is not None and t + WINDOW < limit
        success = gap is not None and 0 < gap <= WINDOW
        if not x:
            status = "no_trigger"
        elif success:
            status = "follow"
        elif not full:
            status = "censored"
        else:
            status = "no_follow"
        order = ("unknown" if gap is None else "tie" if gap == 0 else
                 "reversed" if gap < 0 else "late" if gap > WINDOW else "forward")
        def affected(events):
            return [e for e in events if x and t <= e["ms"] <= t+WINDOW
                    and e["ms"] < min(20000,r["end"])]
        damage = affected(r.get("damage",[]))
        losses = affected(r.get("deaths",[]))
        result.append(dict(row=r, series=r["series"], x=x, y=y, t=t, bs=bb, limit=limit,
                           has_tie=any(b["ms"] == t for b in bb),
                           status=status, full=full, hit=success, gap=gap, order=order,
                           damage=[e for e in damage if e["ms"] < limit],
                           boundary_damage=[e for e in damage if e["ms"] == limit],
                           post_damage=[e for e in damage if e["ms"] > limit],
                           losses=[e for e in losses if e["ms"] <= limit],
                           post_losses=[e for e in losses if e["ms"] > limit]))
    if owners[0] & owners[1] or any(len(pool)>1 or not all(pool) for pool in owners):
        raise ValueError("Cross-player binding required")
    return result


def km(sample):
    # Administrative end at 5s. Event before censor at equal elapsed time.
    table = defaultdict(Counter)
    for z in sample:
        if z["t"] is None:
            continue
        dt = z["gap"] if z["hit"] else min(WINDOW,z["limit"]-z["t"])
        table[dt][z["status"]] += 1
    risk = sum(sum(c.values()) for c in table.values())
    survival = 1.
    curve = []
    for dt,c in sorted(table.items()):
        survival *= 1 - c["follow"]/risk
        curve.append(dict(ms=dt,at_risk=risk,events=c["follow"],censored=c["censored"],
                          admin=c["no_follow"],follow_cdf=1-survival))
        risk -= sum(c.values())
    return curve


def counts(sample):
    curve = km(sample)
    return dict(n=len(sample), triggers=sum(z["x"] is not None for z in sample),
                full=sum(z["full"] for z in sample),
                full_hits=sum(z["hit"] and z["full"] for z in sample),
                status=dict(Counter(z["status"] for z in sample)),
                order=dict(Counter(z["order"] for z in sample if z["x"])),
                km5=curve[-1]["follow_cdf"] if curve and (
                    curve[-1]["ms"]==WINDOW or curve[-1]["follow_cdf"]==1) else None)


def curves(sample):
    return dict(km=km(sample),complete_only=km([z for z in sample if z["full"]]))


def matches(t,stream):
    return any(t < c["ms"] <= t + WINDOW for c in stream)


def distribution(group, conditional):
    # Only full anchors enter the statistic. A donor must remain visible through
    # the recipient deadline. Each assignment to k anchors has (n-k)! completions.
    if conditional:
        group = [z for z in group if z["full"] and z["bs"]]
    if len(group)>16:
        return None
    anchors = sorted((z for z in group if z["full"]),key=lambda z:-z["t"])
    feasible = [[(1<<j, int(matches(a["t"], b["bs"]))) for j,b in enumerate(group)
                 if b["limit"] > a["t"]+WINDOW] for a in anchors]

    @lru_cache(None)
    def solve(i, used):
        if i == len(anchors):
            return (1,)
        ways = [0]*(len(anchors)-i+1)
        for bit, success in feasible[i]:
            if not used & bit:
                for k,n in enumerate(solve(i+1,used|bit)):
                    ways[k+success] += n
        return tuple(ways)

    hist = solve(0,0)
    solve.cache_clear()
    if sum(hist) == 0:
        raise ValueError("Identity assignment missing")
    return hist


def exact(sample, conditional=False):
    groups = defaultdict(list)
    for z in sample:
        groups[z["series"]].append(z)
    hist = [1]
    obs = sum(z["full"] and z["hit"] for z in sample)
    for g in groups.values():
        h = distribution(g,conditional)
        if h is None:
            return dict(method="not_computed",reason="donor_limit",p=None,expected=None,
                        n=sum(z["full"] and (not conditional or bool(z["bs"])) for z in sample),
                        observed=obs,assignments=None,variable=None)
        total = [0]*(len(hist)+len(h)-1)
        for i,n in enumerate(hist):
            for j,m in enumerate(h):
                total[i+j] += n*m
        hist = total
    return dict(method="exact", n=len(hist)-1, observed=obs, expected=sum(i*n for i,n in enumerate(hist))/sum(hist),
                p=sum(hist[obs:])/sum(hist), assignments=sum(hist), variable=sum(n>0 for n in hist)>1)


def bh(ps):
    m = len(ps)
    ordered = sorted(range(m),key=ps.__getitem__)
    result = [1.]*m
    ceiling = 1.
    for i in reversed(range(m)):
        idx = ordered[i]
        ceiling = min(ceiling,ps[idx]*m/(i+1))
        result[idx] = ceiling
    return result
