import unittest
from itertools import permutations, product
from collections import Counter
from dataclasses import replace

from constraints import Rule, verdict, solve, retrieve
from timing import trials, counts, km, exact, matches, bh, origin, distribution
from test_faultline import fake
from review_cases import linked_cases


def make(a=1000, bs=(3000,), limit=20000, last=None):
    r = fake()
    r.update(first_loss=limit,game='g',session=1,number=1,patch="synthetic")
    x,y = r["casts"]
    r["casts"] = [dict(x,ms=a,id="trigger")] + [dict(y,ms=t,id=str(t)) for t in bs]
    if last is not None:
        r["casts"].append(dict(x,ms=last,id="third",ability="z"))
    return r


def sample(*rows):
    return trials(rows,("attack","x","y"))


class Timing(unittest.TestCase):
    def test_multiple_charges(self):
        z=sample(make(bs=(300,1000,4100,3100)))[0]
        self.assertEqual(z["gap"],2100)
        self.assertEqual(z["status"],"follow")
        self.assertEqual(sample(make(bs=(300,500)))[0]["gap"],-500)

    def test_complete_opportunity(self):
        stats=counts(sample(make(limit=6000,bs=()), make(limit=6001,bs=(6000,)),
                            make(limit=4000),make(bs=())))
        self.assertEqual((stats["triggers"],stats["full"],stats["full_hits"]),(4,2,1))
        self.assertEqual(stats["status"],dict(censored=1,follow=2,no_follow=1))

    def test_km_events_before_censor(self):
        data=sample(make(),make(bs=(),limit=3000),make(bs=(5000,)),make(bs=()))
        points=km(data)
        self.assertEqual(points[0]["at_risk"],4)
        self.assertEqual(points[0]["censored"],1)
        self.assertEqual(points[1]["at_risk"],2)
        self.assertAlmostEqual(points[-1]["follow_cdf"],.625)
        self.assertIsNone(counts(sample(make(limit=2000)))["km5"])

    def test_km_no_censoring(self):
        self.assertEqual(counts(sample(make(),make(bs=())))["km5"],.5)

    def test_origin(self):
        self.assertEqual(origin(dict(position=dict(x=-1,y=1000),quality="ok")),(-1,1))
        self.assertIsNone(origin(dict(position=dict(x=40,y=60),quality="gap_exceeded")))

    def test_randomization_against_brute_force(self):
        data=sample(make(),make(a=9000,bs=(500,11000)),make(bs=(),limit=8000),
                    make(bs=(200,),limit=4500))
        for conditional in [False,True]:
            pool=[z for z in data if not conditional or (z["full"] and z["bs"])]
            active=[z for z in pool if z["full"]]
            hist=Counter(sum(matches(z["t"],b["bs"]) for z,b in zip(active,perm))
                         for perm in permutations(pool,len(active))
                         if all(b["limit"]>z["t"]+5000 for z,b in zip(active,perm)))
            self.assertEqual(tuple(hist[i] for i in range(len(active)+1)),distribution(data,conditional))
            stats=exact(data,conditional)
            self.assertEqual(stats["assignments"],sum(hist.values()))

    def test_fdr(self):
        self.assertEqual(bh([]),[])
        for got,expected in zip(bh([.03,.001,1,.03]),[.04,.004,1,.04]):
            self.assertAlmostEqual(got,expected)


class Network(unittest.TestCase):
    rule=Rule("Analyst scenario",("x","y","z"),((1,5000),(1,5000)),5500,version="1.5")

    def test_policy(self):
        self.assertEqual([verdict(self.rule,[1000,3000,3700],m,1000)["status"]
                          for m in self.rule.policies],["conflict","feasible","feasible"])
        self.assertEqual(verdict(self.rule,[1000,3000,4900],"follow",1000)["status"],"conflict")
        self.assertEqual(verdict(self.rule,[1000,None,4900])["status"],"unknown")
        self.assertEqual(verdict(replace(self.rule,observable=False),[1,2,3])["status"],"unknown")

    def test_slack_and_contact(self):
        r=make(last=3700)
        r["damage"]=[dict(id="d",ms=2000)]
        e=retrieve(self.rule,sample(r))["examples"][0]
        self.assertEqual(e["flags"],["damage"])
        self.assertEqual(e["diagnosis"]["fixed_slack_ms"],699)
        self.assertEqual(e["diagnosis"]["stress"][750]["fixed"]["status"],"conflict")

    def test_cutoff(self):
        e=retrieve(self.rule,sample(make(last=3700,limit=4000)))["examples"][0]
        self.assertEqual(e["diagnosis"]["stress"][500]["follow"]["status"],"unknown")

    def test_historical_match(self):
        a,b=make(last=3800),make(bs=(3990,),last=4300)
        b["casts"][0]["id"]="other"
        links=linked_cases(retrieve(self.rule,sample(a,b)),1000,20)
        self.assertEqual(links[0]["historical"][0]["anchor"],"other")
        self.assertIn("near simulated gap",links[0]["historical"][0]["tags"])
        self.assertEqual(links[1]["historical"],[])

    def test_relaxation_preserves_forward(self):
        pair=Rule("test",("x","y"),((1,5000),),10000)
        self.assertEqual(verdict(pair,[200,4200],"relaxed")["status"],"feasible")
        self.assertEqual(verdict(pair,[2000,1100],"relaxed")["status"],"feasible")

    def test_authority(self):
        with self.assertRaises(ValueError):
            replace(self.rule,scope="own_confirmed")
        with self.assertRaises(ValueError):
            replace(self.rule,confirmed=True)
        self.assertTrue(replace(self.rule,scope="own_confirmed",confirmed=True).confirmed)

    def test_solver_against_enumeration(self):
        for lo,hi in product(range(-4,5),repeat=2):
            valid=[(a,b) for a,b in product(range(4),repeat=2) if lo<=b-a<=hi]
            result=solve([("O","A",0,3),("O","B",0,3),("A","B",lo,hi)])
            self.assertEqual(result is not None,bool(valid))
            if valid:
                self.assertEqual(result["B"],[min(b for a,b in valid),max(b for a,b in valid)])
