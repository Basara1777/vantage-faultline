"""Synthetic Phase 2A gate. No licensed fixtures."""
from collections import Counter
from dataclasses import replace
import unittest
from unittest.mock import patch

from constraints import Rule, diagnose, retrieve, verdict
from faultline import baseline, classify, screen, split
from grid import one_game
from review_cases import linked_cases
from test_hybrid import make, sample
from test_regressions import fixture
from timing import exact


def changed_fixture(start=None, instant=None):
    def replay(root, series, game, team, audit):
        from grid import read_feed
        supplement, feed = read_feed(root/"casts"), read_feed(root/"events")
        if start:
            feed[1]["occurredAt"] = start
        if instant:
            supplement[0]["occurred_at"] = instant
        return one_game(root, series, game, team, audit, (supplement,feed))
    with patch("test_regressions.one_game", replay):
        return fixture()


class Gate(unittest.TestCase):
    def test_negative(self):
        self.assertTrue(changed_fixture(start="2026-01-01T00:00:00.550Z")["dirty"])

    def test_instant(self):
        self.assertFalse(changed_fixture(instant="2026-01-01T01:00:00.5+01:00")["dirty"])
        self.assertTrue(changed_fixture(instant="2026-01-01T00:00:00.500001Z")["dirty"])

    def test_forward(self):
        pair = lambda d: ({},dict(ms=1000),dict(ms=1000+d))
        self.assertEqual(baseline([pair(-900)]*20+[pair(200)]*10),(200,0,10))
        self.assertEqual(classify(200,baseline([pair(-900)]*20)),"unknown")

    def test_scope(self):
        for edit in (dict(team="different"),dict(map="other"),dict(roles=[("p","b"),("q","a")])):
            with self.assertRaises(ValueError):
                sample(make(),dict(make(),**edit))
            with self.assertRaises(ValueError):
                screen([make(),dict(make(),**edit)])

    def test_patch(self):
        rows = [make(),dict(make(),patch="other",series=1,start=1)]
        with self.assertRaises(ValueError):
            split(rows,1)
        self.assertEqual(len(split(rows,1,allow_patch_transfer=True)),2)

    def test_tie_charge(self):
        z = sample(make(bs=(1000,1300)))[0]
        self.assertTrue(z["has_tie"])
        self.assertEqual(z["gap"],300)

    def test_contacts(self):
        r = make(limit=4000)
        r["damage"] = [dict(ms=t,id=str(t)) for t in [3999,4000,4500]]
        z = sample(r)[0]
        self.assertEqual([len(z[k]) for k in ("damage","boundary_damage","post_damage")],[1,1,1])

    def test_overtime(self):
        # One anchor, many donors. The guard must also apply before DP for dense blocks.
        rows = sample(make(), *[dict(make(),casts=[]) for _ in range(19)])
        self.assertEqual(exact(rows)["method"],"not_computed")
        self.assertIsNone(exact(rows)["p"])

    def test_exact_event(self):
        from international import event_matches
        self.assertTrue(event_matches("VALORANT Masters - Masters Toronto","Masters Toronto"))
        self.assertFalse(event_matches("Other - Masters Toronto","Masters Toronto"))
        self.assertFalse(event_matches("VCT Americas Extra - Stage","VCT Americas"))


class Network2(unittest.TestCase):
    def rule(self, **kw):
        return Rule("synthetic",("x","y","z"),((1,5000),(1,5000)),4500,version="2.0",**kw)

    def test_minimum(self):
        rule = self.rule()
        outcomes = {m:verdict(rule,[1000,3000,3700],m,1000) for m in rule.policies}
        self.assertEqual(outcomes["min_shift"]["min_shift_ms"],301)
        self.assertEqual(outcomes["rigid_follow"]["status"],"conflict")
        self.assertTrue(outcomes["fixed"]["explanation"])
        self.assertEqual(outcomes["relaxed"]["status"],"feasible")
        self.assertEqual(verdict(rule,[1000,3000,3700],"rigid_follow",100)["bounds"]["C"],[3800,3800])

    def test_budget(self):
        r = self.rule(total_budget_ms=3000)
        self.assertEqual(verdict(r,[1000,3000,3700],"min_shift",1000)["status"],"conflict")
        self.assertEqual(verdict(replace(r,total_budget_ms=3001),[1000,3000,3700],"min_shift",1000)["status"],"feasible")

    def test_maximum(self):
        d = diagnose(self.rule(total_budget_ms=3001),sample(make(last=3700))[0])
        self.assertEqual((d["fixed_slack_ms"],d["adaptive_max_delta_ms"]),(699,1000))

    def test_boundary(self):
        d = diagnose(self.rule(),sample(make(last=3700,limit=4001))[0])
        o = d["stress"][1000]["min_shift"]
        self.assertEqual((o["status"],o["rule_status"],o["within_horizon"]),("unknown","feasible",False))

    def test_second_gap(self):
        rows = [make(last=3700),make(bs=(4000,),last=4900),make(bs=(4000,),last=4001)]
        for i,r in enumerate(rows):
            r["casts"][0]["id"] = str(i)
        links = linked_cases(retrieve(self.rule(),sample(*rows)),1000,10)
        self.assertEqual(links[0]["matches"]["min_shift"],["2"])
        self.assertEqual(links[0]["matches"]["fixed"],[])

    def test_contract(self):
        import contract
        doc = contract.synthetic()
        contract.validate(doc)
        doc["cases"][0]["rule"]["deadline"] += 1
        with self.assertRaises(ValueError):
            contract.validate(doc)
