"""Local release checks. Print only non-reconstructible aggregates."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from statistics import median

from contract import check, synthetic, licensed, canonical, digest, validate
from constraints import MODES
from timing import bh

ROOT = Path("local")


def read(file):
    return json.loads((ROOT/file).read_text(encoding="utf8"))


def compare(old,new):
    check(old["summary"]==new["summary"],"Screening results changed")
    check(len(old["cases"])==len(new["cases"]),"Candidate count changed")
    for a,b in zip(old["cases"],new["cases"]):
        for key in set(a)-{"stress","counters","by_series","conditional","exposure"}:
            check(a[key]==b[key],"Frozen result changed: "+key)
        for key in ("conditional","exposure"):
            check(a[key]=={k:v for k,v in b[key].items() if k!="method"},"Exact test changed")
        check(a["by_series"]==[{k:v for k,v in z.items() if k!="method"} for z in b["by_series"]],
              "Within-series exposure changed")
        for shift in a["stress"]:
            for legacy,m in (("fixed","fixed"),("follow","rigid_follow"),("relaxed","relaxed")):
                check(a["stress"][shift][legacy]==b["stress"][shift][m],"Strategy totals changed")
    return dict(changed_edges=sum(a["counters"]!=b["counters"] for a,b in zip(old["cases"],new["cases"])),
                old=sum(c["counters"] for c in old["cases"]),new=sum(c["counters"] for c in new["cases"]))


def audit():
    doc = licensed()
    validate(doc,schema=True)
    check(canonical(doc)==(ROOT/"licensed_local.2.0.json").read_text(encoding="utf8"),"Stale licensed export")
    check(canonical(synthetic())==(ROOT/"synthetic.2.0.json").read_text(encoding="utf8"),"Stale synthetic export")
    new=read("validation_v2.json")
    result=dict(summary=new["summary"], cases_hash=digest(doc))
    raw=read("v2.json")
    result["coverage"]=raw["report"]
    result["clean_team_rounds"]=sum(not r["dirty"] for r in raw["rounds"])
    if (ROOT/"phase15").exists():
        for f in ("cache.json","replication.json","v2.json"):
            check(read("phase15/"+f)["rounds"]==read(f)["rounds"],"Input population changed")
        result["counter_diff"]=compare(read("phase15/validation_v2.json"),new)
    for family in ("conditional","exposure"):
        tests=[c[family] for c in new["cases"]]
        check(all(t["method"]=="exact" for t in tests),"Unexpected computational guard")
        check(bh([t["p"] for t in tests])==[t["q"] for t in tests],"BH mismatch")
    flags=Counter()
    totals={m:Counter() for m in MODES}
    unique=set()
    edges=set()
    recoveries=stable=0
    for i,example in enumerate(new["examples"]):
        c=example["case"]
        full=[]
        for e in example["evidence"]["examples"]:
            flags.update(e["flags"])
            if not e["full"] or e["diagnosis"]["status"]!="feasible":
                continue
            o=e["diagnosis"]["stress"]["1000"]
            for m in MODES:
                totals[m][o[m]["status"]]+=1
            full.append(o)
            if (o["fixed"]["status"]==o["rigid_follow"]["status"]=="conflict"
                    and o["min_shift"]["status"]=="feasible"):
                unique.add((e["series"],e["session"],e["game"],e["round"]))
                edges.add(i)
                recoveries+=1
                stable+=int(c["stable"])
        if c["team"]=="Cloud9" and c["map"]=="lotus" and c["key"]==["attacker","haunt","arc-rose"]:
            shifts=[o["min_shift"]["min_shift_ms"] for o in full if o["fixed"]["status"]=="conflict"]
            result["lotus"]=dict(full_baselines=len(full),fixed_conflicts=len(shifts),
                                 recovery_median=median(shifts),exposure_q=c["exposure"]["q"],
                                 conditional_q=c["conditional"]["q"])
    result.update(flags=flags,full_pair_stress=totals,
                  recoveries=dict(pairs=recoveries,edges=len(edges),rounds=len(unique),stable_pairs=stable))
    result["schema_sha256"]=sha256(Path("faultline-2.0.schema.json").read_text().encode()).hexdigest()
    return result


if __name__=="__main__":
    results=audit()
    (ROOT/"gate2a.json").write_text(json.dumps(results,indent=2),encoding="utf8")
    print(json.dumps(results))
