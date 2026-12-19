"""Integer millisecond simple temporal network (STN) for explicitly scoped rules."""
from dataclasses import dataclass, asdict
from math import inf

from timing import casts, nearest, origin

LEGACY = ("fixed", "follow", "relaxed")
MODES = ("fixed", "min_shift", "rigid_follow", "relaxed")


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
    policies: tuple[str, ...] | None = None
    relaxed_ms: int = 1000
    version: str = "2.0"
    total_budget_ms: int | None = None

    def __post_init__(self):
        if self.version not in ("1.5", "2.0"):
            raise ValueError("Unknown rule version")
        allowed = LEGACY if self.version == "1.5" else MODES
        if self.policies is None:
            object.__setattr__(self, "policies", allowed)
        if self.total_budget_ms is not None and (self.version == "1.5" or len(self.skills)!=3
                or type(self.total_budget_ms) is not int or self.total_budget_ms < 0):
            raise ValueError("A total budget requires a three-action v2 rule")
        if (type(self.confirmed) is not bool or type(self.observable) is not bool
                or any(type(v) is not int for v in (self.deadline,self.relaxed_ms,*[x for w in self.windows for x in w]))
                or len(set(self.policies)) != len(self.policies)
                or not self.source or not self.trigger or len(self.skills) not in (2,3)
                or len(set(self.skills)) != len(self.skills) or "fixed" not in self.policies
                or len(self.windows) != len(self.skills)-1 or self.deadline <= 0
                or any(lo > hi for lo,hi in self.windows)
                or self.relaxed_ms < 0 or not set(self.policies) <= set(allowed)):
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


def network(rule, times, policy, delta=0, *, unlock=False):
    """Only the penultimate action is perturbed. Only the last may respond."""
    edges = []
    last = len(times)-1
    for i,t in enumerate(times):
        node = "ABC"[i]
        lo = hi = t
        if i == last-1:
            lo = t+delta
            hi = rule.deadline if unlock else lo
        if i == last:
            if policy in ("follow","rigid_follow"):
                lo = hi = t+delta
            if policy in ("follow","min_shift"):
                hi = rule.deadline
        edges.extend([("O",node,lo,hi),("O",node,0,rule.deadline)])
        if i:
            low,high = rule.windows[i-1]
            if i == last and policy == "relaxed":
                low = min(-rule.relaxed_ms,low)
            edges.append(("ABC"[i-1],node,low,high))
    if rule.total_budget_ms is not None:
        edges.append(("A","C",-rule.deadline,rule.total_budget_ms))
    return edges


def explanation(edge):
    u,v,lo,hi = edge
    if lo>hi:
        return f"{v} needs at least {lo} ms but the deadline is {hi} ms."
    if u=="O":
        if lo==hi:
            return f"{v} is fixed at {lo} ms."
        return f"{v} must occur between {lo} and {hi} ms."
    if u=="A" and v=="C":
        return f"The A to C budget is {hi} ms."
    return f"The gap from {u} to {v} must be {lo} to {hi} ms."


def verdict(rule, times, policy="fixed", delta=0, *, horizon=None):
    if policy not in rule.policies or type(delta) is not int or delta < 0:
        raise ValueError("Policy or perturbation outside rule")
    if not rule.observable or len(times)!=len(rule.skills) or None in times:
        return dict(status="unknown", rule_status="unknown", within_horizon=None)
    if any(type(t) is not int or t<0 for t in times):
        raise ValueError("Expected non-negative integer milliseconds")
    edges = network(rule,times,policy,delta)
    bounds = solve(edges)
    target = list(times)
    target[-2] += delta
    if policy in ("rigid_follow","follow"):
        target[-1] += delta
    recovery = None
    if bounds is None:
        core = edges.copy()
        for edge in edges:
            rest = core.copy()
            rest.remove(edge)
            if rest and solve(rest) is None:
                core = rest
        result = dict(status="conflict",constraints=core,
                      explanation=" ".join(map(explanation,core)))
        if policy=="min_shift":
            target[-1] = None
    else:
        target[-1] = bounds["ABC"[len(times)-1]][0]
        if policy=="min_shift":
            recovery = target[-1]-times[-1]
        result = dict(status="feasible", bounds=bounds, earliest_last=target[-1],
                      explanation=f"Delay the last action by {target[-1]-times[-1]} ms." if
                      target[-1]>times[-1] else "The last action can stay on time.")
    inside = None
    if horizon is not None:
        inside = max(t for t in target if t is not None)<horizon
        if inside and target[-1] is None:
            inside = None
    result.update(rule_status=result["status"], within_horizon=inside,
                  min_shift_ms=recovery, proposed_ms=target)
    if inside is False:
        result.update(status="unknown",reason="observation boundary")
    return result


def slack(rule,times):
    k = len(times)-2
    def latest(mode):
        bounds = solve(network(rule,times,mode,unlock=True))
        return bounds["ABC"[k]][1]-times[k]
    gaps = [b-a for a,b in zip(times,times[1:])]
    return dict(fixed_slack_ms=latest("fixed"),
                adaptive_max_delta_ms=latest("min_shift") if "min_shift" in rule.policies else None,
                edge_slack_ms=[dict(lead=d-lo,follow=hi-d) for d,(lo,hi) in zip(gaps,rule.windows)])


def diagnose(rule, trial, shifts=(500,750,1000)):
    r = trial["row"]
    nodes = [trial["x"],trial["y"]]
    if len(rule.skills)==3:
        nodes.append(nearest(nodes[1],casts(r,rule.skills[2])))
    observed = [c["ms"] if c else None for c in nodes]
    trace = dict(times_ms=observed,origins=[origin(c) for c in nodes],
                 xy_cm=[xy(c) for c in nodes],
                 events=[c["id"] if c else None for c in nodes])
    if r["dirty"] or not rule.observable or any(c is None for c in nodes):
        return dict(status="unknown",reason="unobservable",**trace)
    if (tuple(c["ability"] for c in nodes)!=rule.skills
            or len({c["player_id"] for c in nodes})!=2
            or (len(nodes)==3 and nodes[0]["player_id"]!=nodes[2]["player_id"])):
        raise ValueError("Unexpected action/role binding")
    times = [c["ms"] for c in nodes]
    if any(a==b for a,b in zip(times,times[1:])):
        return dict(status="unknown",reason="tie",**trace)
    raw = verdict(rule,times)
    raw.update(trace)
    if raw["status"]=="feasible":
        raw.update(slack(rule,times))
        raw["stress"] = {delta:{mode:verdict(rule,times,mode,delta,horizon=trial["limit"])
                                for mode in rule.policies} for delta in shifts}
    return raw


def xy(c):
    return [c["position"][axis] for axis in ("x","y")] if origin(c) is not None else None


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
        for key in ("boundary_damage","post_damage","post_losses"):
            if z[key]:
                flags.append(key)
        parallel = z["has_tie"] or (len(rule.skills)==3 and z["y"] is not None and
                   any(c["ms"]==z["y"]["ms"] for c in casts(r,rule.skills[2])))
        if parallel and "tie" not in flags:
            flags.append("parallel charge")
        diagnosis = diagnose(rule,z)
        contact = {k:[e["ms"] for e in z[k]] for k in
                   ("damage","boundary_damage","post_damage","losses","post_losses")}
        out.append(dict(series=r["series"],session=r["session"],game=r["game"],round=r["number"],
                        patch=r["patch"], horizon=z["limit"],trigger_ms=z["t"],
                        full=z["full"], origin_zone=origin(z["x"]),
                        follow=z["y"]["id"] if z["y"] else None,
                        flags=flags, contact_ms=contact, has_tie=parallel, status=z["status"],gap=z["gap"],anchor=z["x"]["id"],
                        b_stream=[dict(ms=c["ms"],xy_cm=xy(c)) for c in z["bs"]],
                        contact=[c["id"] for key in contact for c in z[key]],
                        diagnosis=diagnosis))
    return dict(rule=asdict(rule),examples=out)
