"""Synthetic cross-runtime fixtures. No licensed cache access."""
from dataclasses import asdict
from itertools import product
import json
from pathlib import Path

from constraints import Rule, MODES, slack, verdict


def fixtures():
    for n,deadline,delta,horizon,budget in product([2,3],[3800,4500,7000],
            [0,1,699,700,999,1000,1200,3500],[4001,4900,20000],[None,3000,3001]):
        if n==2 and budget is not None:
            continue
        times = [1000,3000,3700][-n:]
        rule = Rule("synthetic",("x","y","z")[:n],((100,3200),(1,5000))[-(n-1):],
                    deadline,total_budget_ms=budget)
        for policy in MODES:
            out = verdict(rule,times,policy,delta,horizon=horizon)
            expected = {k:out[k] for k in ("status","rule_status","within_horizon","proposed_ms","min_shift_ms")}
            yield dict(rule=asdict(rule),times=times,policy=policy,delta=delta,horizon=horizon,
                       expected=dict(output=expected,margins=slack(rule,times)))


if __name__=="__main__":
    path = Path("local/parity.json")
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(list(fixtures())),encoding="utf8")
