"""Synthetic RED fixtures for the phase 1.5 review. No match data."""
from collections import Counter
from pathlib import Path
from unittest.mock import patch
import unittest
import subprocess
import json
import tempfile
from compression import zstd

from faultline import baseline, classify, observations, split
from grid import cohort, one_game, time_ms
from international import overview
from run import card, evaluate
from test_faultline import fake


def event(i, kind, actor='u', target='x', **fields):
    return dict(id=str(i), type=kind, actor=dict(id=actor), target=dict(id=target), **fields)


def fixture(cast_at=500, orphan=None, missing=False):
    team = [dict(team_id='t', team_name='Demo', player_id='u', character_name='mage')]
    game = dict(session='1', game_id='g', patch='1', map='field', started_at='2026-01-01',
                team1_id='t', team1_score='1', team2_score='0')
    series = dict(series_id='s', file='events', ability_supplement='casts', event='Demo')
    state = dict(games=[dict(id='g', finished=False, started=True,
                 teams=[dict(id='t', loadoutValue=1), dict(id='other', loadoutValue=2)],
                 segments=[dict(sequenceNumber=1, teams=[dict(id='t', side='attack')])])])
    def ts(ms):
        return f"2026-01-01T00:00:{ms//1000:02}.{ms%1000:03}Z"
    events = [(0,event(1,'grid-started-feed')), (0,event(2,'round-ended-freezetime',
              includesFullState=True, seriesState=state)), (cast_at,event(3,'player-used-ability')),
              (25000,event(4,'team-won-round','t'))]
    data = dict(events=[dict(seriesId='s', sequenceNumber=i, occurredAt=ts(ms), events=[e])
                        for i,(ms,e) in enumerate(events,1)])
    c = dict(grid_event_id='3', in_grid=True, quality='ok', player_id='u', game_id='g',
             series_id='s', occurred_at=ts(cast_at), ability='x', interpolated=None)
    data['casts'] = [] if missing else [c]
    if orphan is not None:
        data['casts'].append(dict(c, grid_event_id='orphan', occurred_at=ts(orphan)))
    with patch("grid.read_feed", side_effect=lambda path: data[path.name]):
        return one_game(Path('.'), series, game, team, Counter())[0]


class Regressions(unittest.TestCase):
    def test_negative_median(self):
        for d in (-80,0):
            ref = baseline([({},dict(ms=100),dict(ms=100+d))]*10)
            self.assertEqual(classify(-20,ref),'reversed')
            self.assertEqual(classify(0,ref),'tie')
            self.assertNotEqual(classify(20,ref),'reversed')

    def test_player_id(self):
        self.assertEqual(fixture()['casts'][0]['player_id'],'u')

    def test_role_swap(self):
        rows = [dict(fake(i), patch='p', team_name='Demo', roles=[('p','a'),('q','b')]) for i in range(8)]
        rows[-1]['roles'] = [('p','b'),('q','a')]
        self.assertEqual(len(overview(rows)),2)
        with self.assertRaises(ValueError):
            split(rows)

    def test_disjoint_same_owner(self):
        rows=[fake(), fake(1)]
        rows[0]['casts'].pop()
        rows[1]['casts'].pop(0)
        for r in rows:
            r['casts'][0].update(agent='a', player_id='p')
        with self.assertRaises(ValueError):
            observations(rows,('attack','x','y'))

    def test_no_kill(self):
        r=fixture()
        x=r['casts'][0]
        self.assertIn('No elimination',card((r,x,dict(x,ms=2000)),(1000,0,12),False))

    def test_exact_cohort(self):
        from grid import LINEUP
        teams=['Cloud9 GC','Cloud9']
        games=[dict(title='val',series_id=str(i),game_id=str(i),session='1',map='lotus',
                    team1_name=n,team2_name='other',team1_id=str(i),team2_id='z',finished='True',
                    session_valid='True',started_at='2026-01-01') for i,n in enumerate(teams)]
        tables={'val/series.csv':[dict(series_id=str(i),event=e) for i,e in
                                  enumerate(['Game Changers NA - Test','VCT Americas - Test'])],
                'meta/games.csv':games,
                'meta/rosters.csv':[dict(title='val',series_id=str(i),game_id=str(i),session='1',
                    participation_status='active',team_name=n if j<5 else 'other',
                    team_id=str(i) if j<5 else 'z',player_id=str(j),character_name=LINEUP[j%5])
                    for i,n in enumerate(teams) for j in range(10)]}
        with patch('grid.index',side_effect=lambda root,name: tables[name]):
            self.assertEqual(len(cohort(Path('.'))),1)

    def test_reject_old_mixed_audit(self):
        with self.assertRaisesRegex(ValueError,'Mixed|scope'):
            evaluate(dict(rounds=[dict(fake(),competition='Game Changers NA'),fake(1)], audit={}))

    def test_orphan_and_boundary(self):
        self.assertTrue(fixture(orphan=900)['dirty'])
        self.assertFalse(fixture(orphan=20000)['dirty'])

    def test_effective_window(self):
        self.assertFalse(fixture(cast_at=20000,missing=True)['dirty'])
        self.assertTrue(fixture(cast_at=19999,missing=True)['dirty'])

    def test_truncate(self):
        self.assertEqual(time_ms('2026-01-01T00:00:00.123999Z')%1000,123)

    def test_node_session(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            (d/'val').mkdir()
            (d/'local').mkdir()
            (d/'verify.cjs').write_bytes(Path('verify.cjs').read_bytes())
            state=dict(games=[dict(id='g',teams=[dict(id='t',players=[dict(id=i) for i in range(5)])],
                                   segments=[dict(sequenceNumber=1,teams=[dict(id='t',side='attack')])])])
            events=[event(1,'grid-started-feed'),event(2,'series-started-game',target='g'),
                    event(3,'game-started-round',seriesState=state),event(4,'round-ended-freezetime'),
                    event(5,'team-won-round','t')]
            trace=''.join(json.dumps(dict(occurredAt='1970-01-01T00:00:00.000999Z',events=[e]))+'\n'
                          for e in events*2)
            (d/'val/events_s_grid.jsonl.zst').write_bytes(zstd.compress(trace.encode()))
            row=dict(series='s',session=2,game='g',number=1,team='t',side='attack',
                     win=True,first_loss=None,start=0,casts=[])
            (d/'local/cache.json').write_text(json.dumps(dict(rounds=[row])))
            self.assertEqual(subprocess.run(['node',str(d/'verify.cjs'),tmp],capture_output=True).returncode,0)
