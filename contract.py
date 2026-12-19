"""Versioned, offline case exchange. No source event IDs in the view model."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from constraints import Rule, MODES, retrieve, verdict, slack
from review_cases import linked_cases
from timing import trials, counts, curves, exact
from validate_v2 import rotate

VERSION = "2.0.0"
SHIFT = 1000
TOLERANCE = 250
SCHEMA = Path(__file__).with_name("faultline-2.0.schema.json")


def canonical(x):
    return json.dumps(x,sort_keys=True,allow_nan=False,separators=(",",":"))


def digest(x):
    return sha256(canonical(x).encode()).hexdigest()


def test_record(z):
    return dict(method=z["method"],n=z["n"],observed=z["observed"],expected=z["expected"],
                p=z["p"],q=z.get("q"),assignments=str(z["assignments"]) if z["assignments"] else None)


def outcome(o):
    return {k:o[k] for k in ("status","rule_status","within_horizon","min_shift_ms","proposed_ms","explanation")}


def pack(label, side, phase, data, series_count, family_size=None):
    evidence = data["evidence"]
    rule = evidence["rule"]
    stats = data.get("case",data)
    exposure = test_record(stats["exposure"])
    conditional = test_record(stats["conditional"])
    c = stats["stats"]
    stats_view = dict(series=series_count, n=c["n"],triggers=c["triggers"],full=c["full"],
                      hits=c["full_hits"],censored=c["status"].get("censored",0),
                      window_ms=5000, tested_skills=rule["skills"][:2], family_size=family_size,
                      curves=data["curve"],exposure=exposure,conditional=conditional,
                      rotation=stats["controls"])
    rows = evidence["examples"]
    ids = {r["anchor"]:i for i,r in enumerate(rows)}
    if len(ids)!=len(rows):
        raise ValueError("Ambiguous local anchors")
    links = {link["base"]:link["matches"] for link in linked_cases(evidence,SHIFT,TOLERANCE)}
    series = {}
    traces = []
    for r in rows:
        d = r["diagnosis"]
        stress = matches = None
        if "stress" in d:
            tests = d["stress"]
            stress = {mode:outcome(o) for mode,o in tests.get(SHIFT,tests.get(str(SHIFT))).items()}
            matches = {m:[ids[t] for t in hits] for m,hits in links[r["anchor"]].items()}
        traces.append(dict(series=series.setdefault(r["series"],len(series)),patch=r["patch"],
                           round=r["round"],limit_ms=r["horizon"],full=r["full"],status=r["status"],
                           times_ms=d["times_ms"],origins=d["origins"],xy_cm=d["xy_cm"],
                           b_stream=r["b_stream"],contact_ms=r["contact_ms"],has_tie=r["has_tie"],
                           baseline=d["status"],reason=d.get("reason") or d.get("explanation"),
                           fixed_slack_ms=d.get("fixed_slack_ms"),adaptive_max_delta_ms=d.get("adaptive_max_delta_ms"),
                           edge_slack_ms=d.get("edge_slack_ms"),stress=stress,matches=matches))
    return dict(label=label,side=side,phase=phase,rule=rule,rule_hash=digest(rule),
                exploratory=True,statistics=stats_view,rounds=traces)


def envelope(source,cases):
    return json.loads(canonical(dict(version=VERSION,source=source,shift_ms=SHIFT,
                                     tolerance_ms=TOLERANCE,cases=cases)))


def licensed():
    source = json.loads(Path("local/validation_v2.json").read_text(encoding="utf8"))
    cases = []
    for data in source["examples"]:
        c = data["case"]
        label = " / ".join((c["competition"],c["team"],c["map"]))
        cases.append(pack(label,c["key"][0],"holdout",data,len(c["by_series"]),len(source["examples"])))
    for name,label in (("lotus","Cloud9 GC / Lotus"),("pearl","Sentinels / Pearl")):
        for phase,data in zip(("discovery","later"),source["pilots"][name]):
            cases.append(pack(label,"attacker",phase,data,data["series_count"]))
    return envelope("licensed_local",cases)


def synthetic():
    cases = []
    for name,times in [
        ("Signal / Cascade",[(1000,3000,3700),(1000,4000,4001),(1000,4000,3700),
                             (1000,3000,4200),(1000,2100,None)]),
        ("Echo / Crosswind",[(1000,1500),(11000,9000)]*5),
        ("Drift / Terrace",[(1000,None),(2200,2100),(14000,None),(900,900),(1000,3200)])]:
        n = len(times[0])
        rule = Rule("Synthetic analyst scenario",("scan","veil","dash")[:n],
                    ((1,5000),)*(n-1),4500 if n==3 else 15000,
                    total_budget_ms=3200 if n==3 else None)
        rows = []
        for i,ts in enumerate(times):
            # Only invented contact events, keyed by scenario and one-based round.
            damage = {("Signal / Cascade",1):2450, ("Signal / Cascade",3):3550,
                      ("Drift / Terrace",5):2000}.get((name,i+1))
            loss = 16000 if (name,i+1)==("Drift / Terrace",3) else None
            casts = [dict(id=f"{i}-{j}",ability=skill,ms=t,player_id="pq"[j%2],
                          quality="ok",position=dict(x=400*i+1200*j,y=300*(i%3)-600*j))
                     for j,(skill,t) in enumerate(zip(rule.skills,ts)) if t is not None]
            rows.append(dict(team="sample",competition="demo",map="field",lineup=["u","v"],
                             roles=[("p","u"),("q","v")],roster=["p","q"],series="s",side="attacker",
                             patch="demo",number=i+1,game="g",session=1,end=30000,dirty=False,
                             first_loss=loss, casts=casts,
                             damage=[dict(id=f"d{i}",ms=damage)] if damage else [],
                             deaths=[dict(id=f"l{i}",ms=loss)] if loss else []))
        z = trials(rows,("attacker","scan","veil"))
        data = dict(evidence=retrieve(rule,z),stats=counts(z),exposure=exact(z),
                    conditional=exact(z,True),curve=curves(z),controls=rotate(z))
        cases.append(pack(name,"attacker","synthetic",data,1))
    return envelope("synthetic",cases)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def audit_statistics(stats,rows):
    rebuilt = []
    groups = {}
    for row in rows:
        t = row["times_ms"][0]
        b = row["times_ms"][1]
        stream = row["b_stream"]
        limit = row["limit_ms"]
        check(all(0<=e["ms"]<limit for e in stream),"B outside opening")
        for xy,zone in zip(row["xy_cm"],row["origins"]):
            check(zone==([int(x//1000) for x in xy] if xy else None),"Invalid origin")
        for kind,values in row["contact_ms"].items():
            check(all(t<=ms<=t+5000 and ms<20000 for ms in values),"Invalid contact window")
            if kind.startswith("post_"):
                check(all(ms>limit for ms in values),"Invalid post-boundary event")
            elif kind=="damage":
                check(all(ms<limit for ms in values),"Invalid pre-boundary event")
            else:
                check(all(ms==limit for ms in values),"Invalid boundary event")
        rebuilt.append(dict(t=t,gap=b-t if b is not None else None,limit=limit,
                            status=row["status"],full=row["full"],hit=row["status"]=="follow"))
        if row["full"] and limit==20000 and row["xy_cm"][0] and all(e["xy_cm"] for e in stream):
            groups.setdefault(row["series"],[]).append((t,stream))
    check(curves(rebuilt)==stats["curves"],"Invalid survival curve")
    rotation = dict(n=0,before=0,after=0)
    for group in groups.values():
        for i,(t,stream) in enumerate(group):
            rotation["n"]+=1
            for key,bs in (("before",stream),("after",group[(i+1)%len(group)][1])):
                rotation[key]+=any(t<e["ms"]<=t+5000 for e in bs)
    check(rotation==stats["rotation"],"Invalid rotation control")


def validate(doc, *, schema=False):
    if schema:
        from jsonschema import Draft202012Validator
        spec = json.loads(SCHEMA.read_text(encoding="utf8"))
        Draft202012Validator.check_schema(spec)
        error = next(Draft202012Validator(spec).iter_errors(doc),None)
        if error:
            raise ValueError(f"Schema mismatch at {error.json_path} ({error.validator})")
    check(doc["version"]==VERSION and doc["shift_ms"]==SHIFT and doc["tolerance_ms"]==TOLERANCE,
          "Unknown analysis snapshot")
    for case in doc["cases"]:
        rule = Rule(**case["rule"])
        check(rule.version=="2.0" and digest(case["rule"])==case["rule_hash"] and
              tuple(rule.policies)==MODES and case["exploratory"] is True,"Stale rule")
        check((doc["source"]=="synthetic")== (case["phase"]=="synthetic"),"Mixed provenance")
        stats,rows = case["statistics"],case["rounds"]
        check(stats["window_ms"]==5000 and stats["tested_skills"]==rule.skills[:2],"Stale test window")
        check(len(rows)==stats["triggers"]<=stats["n"] and sum(r["full"] for r in rows)==stats["full"]
              and sum(r["status"]=="censored" for r in rows)==stats["censored"]
              and sum(r["full"] and r["status"]=="follow" for r in rows)==stats["hits"],"Denominator error")
        for key in ("conditional","exposure"):
            test = stats[key]
            n = stats["full"] if key=="exposure" else sum(r["full"] and bool(r["b_stream"]) for r in rows)
            check(test["observed"]==stats["hits"] and test["n"]==n,"Invalid exact test")
            check(all((test[k] is not None)==(test["method"]=="exact")
                      for k in ("p","expected","assignments")),"Invalid test method")
            check((test["q"] is not None)==(stats["family_size"] is not None and test["method"]=="exact"),
                  "Invalid BH scope")
        audit_statistics(stats,rows)
        for i,r in enumerate(rows):
            t = r["times_ms"]
            check(len(t)==len(rule.skills)==len(r["xy_cm"])==len(r["origins"]) and t[0] is not None
                  and all(v is None or 0<=v<r["limit_ms"] for v in t)
                  and r["full"]==(t[0]+5000<r["limit_ms"]),"Invalid observed trace")
            gaps = [b["ms"]-t[0] for b in r["b_stream"]]
            gap = min((g for g in gaps if g>0),default=max(gaps,default=None))
            check(t[1]==(None if gap is None else t[0]+gap),"Invalid charge selection")
            status = ("follow" if gap and 0<gap<=5000 else "no_follow" if r["full"] else "censored")
            check(status==r["status"],"Invalid censoring")
            known = rule.observable and None not in t and all(x!=y for x,y in zip(t,t[1:]))
            state = verdict(rule,t)["status"] if known else "unknown"
            check(state==r["baseline"],"Invalid baseline")
            if state!="feasible":
                check(all(r[k] is None for k in ("stress","matches","fixed_slack_ms",
                      "adaptive_max_delta_ms","edge_slack_ms")),"Stress requires valid baseline")
                continue
            check(all(r[k]==v for k,v in slack(rule,t).items()),"Invalid time margins")
            for m in MODES:
                o = verdict(rule,t,m,SHIFT,horizon=r["limit_ms"])
                check(outcome(o)==r["stress"][m],"Stale stress result")
                target = o["proposed_ms"]
                expected = []
                if None not in target:
                    for j,other in enumerate(rows):
                        observed = other["times_ms"]
                        if i!=j and None not in observed and all(
                                abs((b-a)-(v-u))<=TOLERANCE
                                for a,b,u,v in zip(target,target[1:],observed,observed[1:])):
                            expected.append(j)
                check(expected==r["matches"][m],"Invalid historical match")


if __name__=="__main__":
    for obj in ([synthetic(),licensed()] if "--local" in sys.argv else [synthetic()]):
        validate(obj,schema=True)
        path = Path("local") / (obj["source"]+".2.0.json")
        path.parent.mkdir(exist_ok=True)
        path.write_text(canonical(obj),encoding="utf8")
        print(obj["source"],len(obj["cases"]),"cases",digest(obj))
