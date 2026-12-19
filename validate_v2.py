"""Offline validation. Only non-reconstructible totals are printed."""
from collections import Counter,defaultdict
from itertools import permutations
import json
from pathlib import Path
from statistics import median

from faultline import identity, opening, split, guard
from timing import trials, counts, exact, bh, origin, curves, matches, WINDOW
from constraints import Rule, retrieve
from grid import boundary

OUT = Path("local")


def cohort_groups(rows):
    groups = defaultdict(list)
    for r in rows:
        if not r["dirty"]:
            groups[identity(r), r["side"]].append(r)
    return [sorted(g,key=lambda r:r["start"]) for g in groups.values()]


def discover(train):
    guard(train)
    support = defaultdict(Counter)
    for r in train:
        first = opening(r)
        for a,b in permutations(first,2):
            if first[a]["player_id"] == first[b]["player_id"]:
                continue
            t = first[a]["ms"]
            end = boundary(r)
            if t+WINDOW < end and matches(t,[c for c in r["casts"] if c["ability"] == b]):
                support[r["side"],a,b][r["series"]] += 1
    return [k for k,c in sorted(support.items()) if sum(c.values()) >= 5 and len(c)>=2]


def rotate(sample):
    groups = defaultdict(list)
    for z in sample:
        if z["full"] and z["limit"]==20000:
            groups[z["series"]].append(z)
    def pixels(streams):
        return Counter((origin(c),c["ms"],c["position"]["x"],c["position"]["y"])
                       for stream in streams for c in stream)
    before = after = n = 0
    for group in groups.values():
        group = [z for z in group if origin(z["x"]) is not None
                 and all(origin(c) is not None for c in z["bs"])]
        streams = [z["bs"] for z in group]
        shifted = streams[1:] + streams[:1]
        if pixels(streams)!=pixels(shifted):
            raise ValueError("Changed individual locations")
        n += len(group)
        before += sum(z["hit"] for z in group)
        after += sum(matches(z["t"],s) for z,s in zip(group,shifted))
    return dict(n=n,before=before,after=after)


def stress_counts(evidence):
    stress = [e["diagnosis"]["stress"] for e in evidence["examples"] if "stress" in e["diagnosis"]]
    return {shift:{mode:Counter(s[shift][mode]["status"] for s in stress) for mode in evidence["rule"]["policies"]}
            for shift in (500,750,1000)}


def assess(rows,key):
    sample = trials(rows,key)
    stats = counts(sample)
    groups = defaultdict(list)
    for z in sample:
        groups[z["series"]].append(z)
    success = [z for z in sample if z["full"] and z["hit"]]
    slack = [WINDOW-z["gap"] for z in success]
    counter = [z for z in sample if z["order"] in ("late","reversed")
               or (not z["hit"] and (z["damage"] or z["losses"]))]
    result = dict(team=rows[0]["team_name"],map=rows[0]["map"],key=key,
                  competition=rows[0]["competition"], stats=stats, exposure=exact(sample),
                  conditional=exact(sample,True), by_series=[exact(g) for g in groups.values()],
                  slack=median(slack) if slack else None, counters=len(counter),
                  controls=rotate(sample),versions=Counter(r["patch"] for r in rows))
    result["stable"] = (len(success)>=4 and 2*len(success)>=stats["full"] and
                       all(s["expected"] is not None and s["observed"]>s["expected"] for s in result["by_series"]))
    result["tight"] = bool(slack and median(slack)<=1000)
    return result,sample


def summarize(rows):
    groups = cohort_groups(rows)
    candidates = []
    refs = []
    eligible = 0
    for group in groups:
        depth = len(set(r["series"] for r in group))
        if depth<4:
            continue
        eligible += 1
        train, held = split(group,depth-2,allow_patch_transfer=True)
        for key in discover(train):
            result,sample = assess(held,key)
            result["train"] = counts(trials(train,key))
            candidates.append(result)
            refs.append(sample)
    for method in ("exposure","conditional"):
        ps = [c[method]["p"] for c in candidates]
        for c,q in zip(candidates,bh([1 if p is None else p for p in ps])):
            c[method]["q"] = None if c[method]["p"] is None else q
    totals = Counter()
    examples = []
    for c,sample in zip(candidates,refs):
        ctrl = c["controls"]
        gates = dict(stable=c["stable"],tight=c["tight"],counter=c["counters"]>0,
                     exposure_q=c["exposure"]["q"] is not None and c["exposure"]["q"]<=.1,
                     paired_q=c["conditional"]["q"] is not None and c["conditional"]["q"]<=.1)
        gates["demo"] = all(gates[k] for k in ("stable","tight","counter"))
        gates["supported"] = all(gates.values())
        gates["illusion"] = (c["stats"]["full_hits"]>=4 and c["conditional"]["p"] is not None and c["conditional"]["p"]>.1
                             and ctrl["before"]!=ctrl["after"])
        totals.update(gates)
        c["gates"] = gates
        rule = Rule("Exploratory VCT opening hypothesis", c["key"][1:], ((1,5000),),15000)
        record = retrieve(rule,sample)
        c["stress"] = stress_counts(record)
        full_ids = {z["x"]["id"] for z in sample if z["full"]}
        margin = [e["diagnosis"]["fixed_slack_ms"] for e in record["examples"]
                  if e["anchor"] in full_ids and e["diagnosis"]["status"]=="feasible"]
        c["fixed_margin"] = median(margin) if margin else None
        c["exploratory"] = bool(c["stable"] and c["counters"] and len(margin)>=4 and median(margin)<=1000)
        totals["exploratory"] += c["exploratory"]
        examples.append(dict(case=c,evidence=record,curve=curves(sample)))
    return dict(groups=len(groups),eligible=eligible,candidates=len(candidates),gates=totals,
                families=Counter(c["competition"] for c in candidates)), candidates,examples


def pilot(name,key,cut):
    rows = json.loads((OUT/name).read_text(encoding="utf8"))["rounds"]
    train,held = split(rows,cut,allow_patch_transfer=True)
    samples = [trials(g,key) for g in [train,held]]
    rule = (Rule("GC NA historical hypothesis",(*key[1:],"high-gear"),((1,5000),(1,5000)),15000)
            if cut==4 else Rule("Pearl historical hypothesis",key[1:],((1,5000),),15000))
    results = []
    for sample in samples:
        search = retrieve(rule,sample)
        flags = Counter(flag for e in search["examples"] for flag in e["flags"])
        results.append(dict(stats=counts(sample),curve=curves(sample), exposure=exact(sample),
                            series_count=len({z["series"] for z in sample}), controls=rotate(sample),
                            conditional=exact(sample,True), flags=flags,stress=stress_counts(search),
                            diagnosis=Counter(e["diagnosis"]["status"] for e in search["examples"]),
                            evidence=search))
    return results


def main():
    data = json.loads((OUT/"v2.json").read_text(encoding="utf8"))
    summary,cases,examples = summarize(data["rounds"])
    pilots = dict(pearl=pilot("replication.json",("attacker","stealth-drone","nebula-dissipate"),6),
                  lotus=pilot("cache.json",("attacker","relay-bolt","snake-bite"),4))
    (OUT/"validation_v2.json").write_text(json.dumps(dict(summary=summary,cases=cases,examples=examples,
                                             pilots=pilots),indent=2),encoding="utf8")
    print(summary)
    for name,parts in pilots.items():
        for p in parts:
            print(name,{k:v for k,v in p.items() if k not in ("evidence","curve")})


if __name__=="__main__":
    main()
