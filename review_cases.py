"""Local-only retrieval. No identities, timestamps or event keys on stdout."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

OUT = Path("local")


def linked_cases(record, shift=1000, tolerance=250):
    """Look for observed gap analogues, never interpret them as interventions."""
    if shift < 0 or tolerance < 0:
        raise ValueError("Negative search parameter")
    evidence = record["examples"]
    pointers = []
    for row in evidence:
        diagnosis = row["diagnosis"]
        if diagnosis["status"] != "feasible":
            continue
        if shift not in (500,750,1000):
            raise ValueError("Choose a tested delay")
        stress = diagnosis["stress"]
        outcomes = stress[shift] if shift in stress else stress[str(shift)]
        # Legacy trace links retain their original first-gap-only semantics.
        legacy = record["rule"]["version"] == "1.5"
        direction = 1 if len(record["rule"]["skills"])==3 else -1
        target = row["gap"] + direction*shift
        links = []
        matches = {policy:[] for policy in outcomes}
        targets = {}
        for policy, result in outcomes.items():
            times = result["proposed_ms"]
            targets[policy] = None if None in times else [b-a for a,b in zip(times,times[1:])]
        for other in evidence:
            if other["anchor"] == row["anchor"]:
                continue
            tags = list(other["flags"])
            times = other["diagnosis"]["times_ms"]
            if None not in times:
                gaps = [b-a for a,b in zip(times,times[1:])]
                for policy,expected in targets.items():
                    if expected and len(gaps)==len(expected) and all(
                            abs(x-y)<=tolerance for x,y in zip(expected,gaps)):
                        matches[policy].append(other["anchor"])
                        if not legacy:
                            tags.append("near "+policy)
            if legacy and other["gap"] is not None and abs(other["gap"]-target)<=tolerance:
                tags.append("near simulated gap")
            if tags:
                links.append(dict(anchor=other["anchor"], tags=tags,
                                  same_patch=other["patch"]==row["patch"],
                                  same_origin_zone=(other["origin_zone"]==row["origin_zone"]
                                                    if row["origin_zone"] and other["origin_zone"] else None)))
        pointers.append(dict(base=row["anchor"],target_ms=target,targets=targets,matches=matches,
                             simulation=outcomes, historical=links))
    return pointers


def main():
    parser = ArgumentParser()
    parser.add_argument("case",choices=["lotus","pearl","haunt","wolves"])
    parser.add_argument("--shift",type=int,choices=[500,750,1000],default=1000)
    parser.add_argument("--tolerance",type=int,default=250)
    args=parser.parse_args()
    data=json.loads((OUT/"validation_v2.json").read_text(encoding="utf8"))
    if args.case in data["pilots"]:
        earlier,later = data["pilots"][args.case]
        record=dict(rule=later["evidence"]["rule"], examples=[])
        for label,phase in [("discovery",earlier),("later",later)]:
            record["examples"].extend(dict(e,phase=label) for e in phase["evidence"]["examples"])
    else:
        team,level,a,b = {"haunt":("Cloud9","lotus","haunt","arc-rose"),
                          "wolves":("WOLVES ESPORTS","split","cyber-cage","dark-cover")}[args.case]
        record, = [e["evidence"] for e in data["examples"] if e["case"]["team"]==team
                   and e["case"]["map"]==level and e["case"]["key"]==["attacker",a,b]]
    links=linked_cases(record,args.shift,args.tolerance)
    target=OUT/f"review_{args.case}.json"
    target.write_text(json.dumps(dict(record=record, links=links,shift=args.shift,tolerance=args.tolerance),
                                 indent=2),encoding="utf8")
    print(args.case, len(links),"base cases",Counter(tag for e in record["examples"] for tag in e["flags"]),
          "bases with a fixed-policy match",sum(bool(link["matches"]["fixed"]) for link in links))


if __name__=="__main__":
    main()
