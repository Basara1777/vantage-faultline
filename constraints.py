"""Integer millisecond simple temporal network (STN) for explicitly scoped rules."""
from dataclasses import dataclass, asdict
from math import inf

from timing import casts, nearest, origin

MODES = ("fixed", "follow", "relaxed")


@dataclass(frozen=True)
class Rule:
    source: str
    skills: tuple[str, ...]
    # Each link is an inclusive interval for t_next - t_prev.
    windows: tuple[tuple[int,int], ...]
    deadline: int
    scope: str = "opponent_hypothesis"
    trigger: str = "first A after freeze, before first elimination and 20 s"
    observable: bool = True
    confirmed: bool = False
    policies: tuple[str, ...] = MODES
    relaxed_ms: int = 1000
    version: str = "1.5"

    def __post_init__(self):
        if (not self.source or not self.trigger or len(self.skills) not in (2,3)
                or len(set(self.skills)) != len(self.skills) or "fixed" not in self.policies
                or len(self.windows) != len(self.skills)-1 or self.deadline <= 0
                or any(lo > hi for lo,hi in self.windows)
                or self.relaxed_ms < 0 or not set(self.policies) <= set(MODES)):
            raise ValueError("Invalid timing specification")
        if self.scope not in {"opponent_hypothesis","own_confirmed"}:
            raise ValueError("Unknown scope")
        if (self.scope == "own_confirmed") != self.confirmed:
            raise ValueError("Coach confirmation required for own execution review")


def solve(intervals):
    """Difference-bound closure. Origin O is fixed at 0. Negative cycles are infeasible."""
    nodes = sorted({"O"} | {k for u,v,_,_ in intervals for k in (u,v)})
    d = {u:{v:(0 if u==v else inf) for v in nodes} for u in nodes}
    for u,v,lo,hi in intervals:
        d[u][v] = min(d[u][v],hi)
        d[v][u] = min(d[v][u],-lo)
    for k in nodes:
        for i in nodes:
            for j in nodes:
                d[i][j] = min(d[i][j],d[i][k]+d[k][j])
    if any(d[i][i]<0 for i in nodes):
        return None
    return {i:[-d[i]["O"],d["O"][i]] for i in nodes if i!="O"}


def verdict(rule, times, policy="fixed", delta=0):
    if policy not in rule.policies or delta < 0:
        raise ValueError("Policy or perturbation outside rule")
    if not rule.observable or len(times)!=len(rule.skills) or None in times:
        return dict(status="unknown")
    # Pair mode perturbs A, chain mode perturbs B. Last player can either
    # hold their timestamp or delay to re-establish the original spacing.
    proposed = list(times)
    proposed[-2] += delta
    windows = list(rule.windows)
    if policy == "relaxed":
        windows[-1] = (min(-rule.relaxed_ms,windows[-1][0]),windows[-1][1])
    edges = []
    for i,t in enumerate(proposed):
        k = "ABC"[i]
        lo = hi = t
        if i == len(times)-1 and policy == "follow":
            lo = times[-1]+delta
            hi = rule.deadline
        edges.extend([("O",k,lo,hi),("O",k,0,rule.deadline)])
        if i:
            edges.append(("ABC"[i-1], k, *windows[i-1]))
    bounds = solve(edges)
    if bounds is None:
        # Irreducible conflict, not necessarily a unique minimum-cardinality set.
        core = edges.copy()
        for edge in edges:
            rest = core.copy()
            rest.remove(edge)
            if rest and solve(rest) is None:
                core = rest
        return dict(status="conflict", constraints=core)
    return dict(status="feasible",bounds=bounds, earliest_last=bounds["ABC"[len(times)-1]][0])


def diagnose(rule, trial, shifts=(500,750,1000)):
    r = trial["row"]
    nodes = [trial["x"],trial["y"]]
    if len(rule.skills)==3:
        nodes.append(nearest(nodes[1],casts(r,rule.skills[2])))
    if r["dirty"] or not rule.observable or any(c is None for c in nodes):
        return dict(status="unknown")
    if (tuple(c["ability"] for c in nodes)!=rule.skills
            or len({c["player_id"] for c in nodes})!=2
            or (len(nodes)==3 and nodes[0]["player_id"]!=nodes[2]["player_id"])):
        raise ValueError("Unexpected action/role binding")
    times = [c["ms"] for c in nodes]
    if any(a==b for a,b in zip(times,times[1:])):
        return dict(status="unknown",reason="tie")
    raw = verdict(rule,times)
    raw.update(origins=[origin(c) for c in nodes],events=[c["id"] for c in nodes])
    if raw["status"]=="feasible":
        # Latest feasible time of the perturbed event with the other steps fixed.
        k = len(nodes)-2
        latest = min(rule.deadline,times[-1]-rule.windows[-1][0])
        if k:
            latest = min(latest,times[k-1]+rule.windows[k-1][1])
        raw["fixed_slack_ms"] = latest-times[k]
        raw["stress"] = {}
        for delta in shifts:
            outcomes = {}
            for policy in rule.policies:
                # Do not claim a replay beyond the historical observation boundary.
                last = times[-1] + (delta if policy=="follow" else 0)
                result = verdict(rule,times,policy,delta)
                if (max(times[-2]+delta,last,result.get("earliest_last",0))>=trial["limit"]):
                    result = dict(status="unknown",reason="observation boundary")
                outcomes[policy] = result
            raw["stress"][delta] = outcomes
    return raw


def retrieve(rule, sample):
    """Local event pointers. Contact marks co-occurrence, never cause."""
    out = []
    for z in sample:
        if z["x"] is None:
            continue
        r = z["row"]
        flags = [z["order"]] if z["order"] in ("reversed","late","tie") else []
        if z["damage"]:
            flags.append("damage")
        if z["losses"]:
            flags.append("team loss")
        diagnosis = diagnose(rule,z)
        out.append(dict(series=r["series"],session=r["session"],game=r["game"],round=r["number"],
                        patch=r["patch"], horizon=z["limit"],trigger_ms=z["t"],
                        full=z["full"], origin_zone=origin(z["x"]),
                        follow=z["y"]["id"] if z["y"] else None,
                        flags=flags, status=z["status"],gap=z["gap"],anchor=z["x"]["id"],
                        contact=[c["id"] for c in z["damage"]+z["losses"]],
                        diagnosis=diagnosis))
    return dict(rule=asdict(rule),examples=out)
