import unittest
import json
from pathlib import Path

from faultline import (baseline, blocks, classify, delay, expectation, hit, observations,
                       opening, permutation, screen, split)


def cast(ms, ability, agent):
    return dict(ms=ms, ability=ability, agent=agent,player_id=agent)


def fake(i=0):
    return dict(series=i, side="attack", start=i, end=60000, first_loss=None,
                lineup=["a","b"], roster=["p","q"], roles=[("p","a"),("q","b")], team="t", competition="c", map="m",
                dirty=False, win=True, gear=[1, 2], casts=[cast(1000, "x", "a"), cast(2000, "y", "b")])


class Pilot(unittest.TestCase):
    def test_cutoff(self):
        self.assertEqual(set(opening(dict(fake(), first_loss=2000))), {"x"})
        self.assertFalse(opening(dict(fake(), first_loss=0)))
        self.assertFalse(opening(dict(fake(), casts=[cast(20000, "z", "c")])))

    def test_dirty(self):
        self.assertFalse(observations([dict(fake(), dirty=True)], ("attack", "x", "y")))

    def test_earliest_only(self):
        r = fake()
        r["casts"] = r["casts"] * 3 + [cast(100, "x", "a")]
        self.assertEqual(opening(r)["x"]["ms"], 100)
        self.assertEqual(len(opening(r)), 2)

    def test_uncertain(self):
        ref = (500, 0, 10)
        self.assertEqual(classify(None, ref), "unpaired")
        self.assertEqual(classify(0, ref), "tie")
        self.assertEqual(classify(-1, ref), "reversed")
        self.assertEqual(classify(1501, ref), "outlier")
        self.assertEqual(classify(1500, ref), "in band")
        self.assertFalse(hit(0))
        self.assertTrue(hit(5000))

    def test_do_not_join_rounds(self):
        a, b = fake(), fake()
        a["casts"].pop()
        b["casts"].pop(0)
        rows = observations([a, b], ("attack", "x", "y"))
        self.assertTrue(all(delay(x, y) is None for _, x, y in rows))
        self.assertEqual(expectation(blocks(rows)), 0.5)
        self.assertFalse(blocks(rows, True))
        with self.assertRaises(ValueError):
            baseline(rows)

    def test_different_players(self):
        r = fake()
        r["casts"] = [cast(1000, "x", "a"), cast(2000, "y", "a")]
        self.assertEqual(screen([dict(r, series=i) for i in range(20)]), [])

    def test_minimum_and_no_outcome_leak(self):
        rows = [fake(i) for i in range(10)]
        self.assertFalse(screen(rows[:9]))
        self.assertEqual(screen(rows), screen([dict(r, win=False) for r in rows]))
        self.assertEqual(screen(rows)[0][1], 10)
        self.assertEqual(screen(rows)[0][0], 0)

    def test_series_split(self):
        rows = [fake(i) for i in range(11)]
        self.assertEqual([len(s) for s in split(rows)], [4, 7])
        with self.assertRaises(ValueError):
            split(rows + [dict(fake(), start=20)])

    def test_no_mixing(self):
        rows = [fake(i) for i in range(8)]
        for field in ("team", "competition", "map", "lineup", "roster"):
            with self.assertRaises(ValueError):
                split(rows + [dict(fake(9), **{field:"other"})])

    def test_null(self):
        rows = observations([fake(i) for i in range(10)], ("attack", "x", "y"))
        self.assertEqual(permutation(rows, draws=30), (10, 1))

    @unittest.skipUnless(Path("local/cache.json").exists(), "licensed pilot absent")
    def test_real_reproduction(self):
        data = json.loads(Path("local/cache.json").read_text(encoding="utf8"))
        self.assertEqual(data.get("scope"), "GC-NA-v2")
        fit, hold = split([r for r in data["rounds"] if r["competition"] == "Game Changers NA"],
                          allow_patch_transfer=True)
        self.assertEqual((len(fit), len(hold)), (84, 63))
        key = screen(fit)[0][2]
        ref = baseline(observations(fit, key))
        self.assertEqual(ref, (214, 104.5, 10))
        rows = observations(hold, key)
        self.assertEqual(sum(hit(delay(x, y)) for r, x, y in rows), 1)
        self.assertEqual(sum(classify(delay(x, y), ref) == "reversed" for r, x, y in rows), 3)


if __name__ == "__main__":
    unittest.main()
