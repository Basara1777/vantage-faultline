"""Independent small-domain schedule oracle and hostile snapshot checks."""
from dataclasses import replace
from importlib.util import find_spec
from itertools import combinations, product
import time
import unittest

import contract
from constraints import Rule, MODES, slack, verdict
from test_hybrid import make, sample
from timing import exact


class Exhaustive(unittest.TestCase):
    def test_enumerate(self):
        for n in (2,3):
            windows = ((1,3),(1,4))[-(n-1):]
            budgets = (None,3,5) if n==3 else (None,)
            for budget,ts in product(budgets,combinations(range(7),n)):
                rule = Rule("small",("x","y","z")[:n],windows,6,total_budget_ms=budget,relaxed_ms=1)
                def legal(delta,last,mode):
                    if ts[-2]+delta>6 or last>6:
                        return False
                    if n==3 and (not 1<=ts[1]+delta-ts[0]<=3 or
                                 (budget is not None and last-ts[0]>budget)):
                        return False
                    return (-1 if mode=="relaxed" else 1)<=last-ts[-2]-delta<=4
                if not legal(0,ts[-1],"fixed"):
                    continue
                maximum = {}
                for m in MODES:
                    for d in range(8):
                        choices = (range(ts[-1],7) if m=="min_shift" else
                                   [ts[-1]+d] if m=="rigid_follow" else [ts[-1]])
                        feasible = [c for c in choices if legal(d,c,m)]
                        result = verdict(rule,ts,m,d)
                        self.assertEqual(result["rule_status"],"feasible" if feasible else "conflict")
                        if feasible:
                            maximum[m]=d
                            self.assertEqual(result["earliest_last"],min(feasible))
                            if m=="min_shift":
                                self.assertEqual(result["min_shift_ms"],min(feasible)-ts[-1])
                margins=slack(rule,ts)
                self.assertEqual(margins["fixed_slack_ms"],maximum["fixed"])
                self.assertEqual(margins["adaptive_max_delta_ms"],maximum["min_shift"])

    def test_unknown_and_direction(self):
        rule=Rule("scenario",("x","y"),((1,5),),10)
        self.assertEqual(verdict(replace(rule,observable=False),[1,2])["status"],"unknown")
        self.assertEqual(verdict(rule,[1,2],"fixed",1)["status"],"conflict")
        with self.assertRaises(ValueError):
            verdict(rule,[1,2],"follow",1)
        with self.assertRaises(ValueError):
            verdict(rule,[1,2],"min_shift",0.25)

    def test_dense_guard(self):
        rows = sample(*[make() for _ in range(20)])
        t = time.perf_counter()
        for conditional in (True,False):
            self.assertIsNone(exact(rows,conditional)["p"])
        self.assertLess(time.perf_counter()-t,0.5)

    def test_mutations(self):
        for key in ("provenance","rotation","censor","curve","stress","origin","near","charge"):
            doc=contract.synthetic()
            case=doc["cases"][0]
            row=case["rounds"][0]
            stats=case["statistics"]
            if key=="provenance":
                doc["source"]="licensed_local"
            elif key=="rotation":
                stats["rotation"]["after"]+=1
            elif key=="censor":
                stats["censored"]+=1
            elif key=="curve":
                stats["curves"]["km"][0]["at_risk"]+=1
            elif key=="stress":
                row["stress"]["min_shift"]["min_shift_ms"]=0
            elif key=="origin":
                row["origins"][0][1]+=1
            elif key=="near":
                row["matches"]["fixed"]=[0]
            else:
                row["b_stream"][0]["ms"]+=1
            with self.subTest(key=key), self.assertRaises(ValueError):
                contract.validate(doc)

    @unittest.skipUnless(find_spec("jsonschema"),"Install the contract validator")
    def test_strict_schema(self):
        doc=contract.synthetic()
        contract.validate(doc,schema=True)
        doc["cases"][0]["rounds"][0]["player_id"]="unexpected"
        with self.assertRaisesRegex(ValueError,"Schema mismatch"):
            contract.validate(doc,schema=True)
