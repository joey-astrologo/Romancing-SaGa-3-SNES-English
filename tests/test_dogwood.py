"""Exercise the two panel revisions before adding more battle positions."""
from pathlib import Path
import json
import unittest
import zlib

from tools import dogwood as g,dogwood_forest as forest,throne_timed as timed


class Dogwood(unittest.TestCase):
    def test_composition(self):
        parent=(g.previous.ROOT/'test.sfc').read_bytes()
        image=g.combine(parent)
        self.assertEqual(image,(g.ROOT/'test.sfc').read_bytes())
        earlier=g.chapter.build(parent)
        self.assertEqual(g.actions.timed(earlier),(g.NEW/'test.sfc').read_bytes())
        self.assertEqual(g.actions.TIMED,g.TIMED)
        with self.assertRaisesRegex(ValueError,'Expected Chestnut'):
            g.combine(image)

    def test_interpreter_limits(self):
        from tools import rowan_build
        sm=g.previous.story_map
        base=sm.script_progress.translated(rowan_build.build())
        report=sm.assemble(g.ROOT,g.ROOT/'extra',g.SHA,base,throne=True,audience='resolve',
                           palace=g.ROOT/'palace')
        self.assertEqual(report,json.loads((sm.ROOT/'dogwood/records.json').read_text()))
        self.assertEqual([report['stats'][k]for k in ('records','scripts','observed','both')],[281,78,75,39])
        rows=report['events']
        self.assertFalse(rows[0xb6e]['seen'])
        self.assertEqual([v[0]for v in rows[0xb65]['translated']],[72805,72809])
        self.assertEqual([rows[n]['seen']['katarina'] for n in (0xb6c,0xb65,0xb6d,0x496)],
                         [17230,17554,17906,18778])
        self.assertTrue(report['exclude_limits'])

    def test_shortcuts(self):
        a,b=g.panels(g.ROOT),g.panels(g.NEW,candidate=g.TIMED)
        for run in (a,b):
            self.assertEqual(run['commands'],dict(frames=9460,calls=49,video=784))
            self.assertEqual([r['margins']for r in run['rows']],[[3,5],[27,28],[9,9]])
        self.assertEqual([r['clocks']for r in b['rows']],[0,0,19994])
        self.assertEqual([r['clocks']for r in a['rows']],[31886,25140,19994])

    def test_changed_forest(self):
        old=(g.ROOT/'test.sfc').read_bytes()
        with self.assertRaisesRegex(ValueError,'Changed first fight or return for item 0'):
            g.wallet(g.ROOT,old)
        cases=[forest.diagnostic(i)for i in range(8)]
        self.assertEqual([c['item']for c in cases if not c['equal']],['Balm','Celestial Dust'])
        self.assertEqual([c['sample']for c in cases if not c['equal']],[14324,13515])
        self.assertEqual(sum(c['frames']for c in cases),54517)

    def test_exit_repair(self):
        old=g.exits(g.ROOT/'exits')
        new=g.recheck_exits()
        for i,counts in ((0,(61,74)),(6,(120,57))):
            result=old[i]['summary']
            self.assertEqual((result['before'],result['after']),counts)
            self.assertEqual(new[i]['same'],counts[0])
            self.assertEqual(new[i]['same']+new[i]['neither'],120)
        self.assertEqual(sum(v['earlier']+v['later'] for v in new.values()),0)

    def test_player_name_control(self):
        # The field movie agrees after the fight through frame 34987.
        # Only a later enemy contact changes. Keep this study separate.
        key='camp/monika/WWWWWWWW'
        left,right=[path/key for path in (g.previous.ROOT,g.NEW)]
        self.assertEqual((left/'trace.tsv').read_bytes(),(right/'trace.tsv').read_bytes())
        a,b=[zlib.decompress((p/'states.z').read_bytes())for p in (left,right)]
        start=(34988-1100)*1283
        self.assertEqual(len(a),len(b))
        self.assertTrue(a[:start]==b[:start])
        self.assertNotEqual(a[start+0x30d],b[start+0x30d])
        self.assertEqual({q.name for q in left.glob('*.png') if q.read_bytes()!=(right/q.name).read_bytes()},
                         {'end.png'})

    def test_palace_replay(self):
        report=timed.verify()
        self.assertEqual((report['pictures'],report['boss']),(99,6684))
        for filename in ('selector/lookups.tsv','markers53/routes.bin'):
            self.assertEqual((g.ROOT/'palace'/filename).read_bytes(),(g.NEW/'palace'/filename).read_bytes())

    def test_spell_controls(self):
        result=g.spells(g.ROOT)
        self.assertEqual((result['distinct'],result['casts'],result['slots']),(42,57,5))
        self.assertEqual(result['shifts'],533)
