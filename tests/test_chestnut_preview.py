"""Private end-to-end Chestnut checks, including two intentionally excluded builds."""
import json
import unittest
from tools import chestnut_preview as x, story_map as sm, rowan_build


class ChestnutPreview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.image=(x.ROOT/'test.sfc').read_bytes()

    def test_exact_build(self):
        self.assertEqual(self.image,x.build())
        self.assertEqual(x.control(self.image),(x.ROOT/'commands/control/test.sfc').read_bytes())
        for d in (x.c.TRIAL,x.c.CHECKED):
            with self.assertRaisesRegex(ValueError,'Wrong command candidate'):
                x.control((d/'test.sfc').read_bytes())

    def test_openings(self):
        base=sm.script_progress.translated(rowan_build.build())
        result=sm.assemble(x.ROOT,x.ROOT/'limits',x.SHA,base,throne=True,
                           audience='promise',palace=x.palace.ROOT)
        self.assertEqual(result,json.loads((sm.ROOT/'chestnut-restored/records.json').read_text()))
        self.assertEqual(tuple(result['stats'][k]for k in ('records','scripts','observed','both')),
                         (277,75,74,36))
        rows=result['events']
        self.assertEqual(rows[0xb67]['seen'],{'katarina':17084})
        self.assertEqual(rows[0xb64]['seen'],{'katarina':17138})
        self.assertEqual(rows[0xb6c]['seen'],{'katarina':17230})
        for n in (0xb60,0xb61,0xb6e,0x554,0x4c0):
            self.assertFalse(rows[n]['seen'])
        self.assertFalse(rows[0xb6c]['translated'])
        self.assertEqual({e['event'] for e in rows if 'katarina'in e['seen'] and int(e['event'],16)>=0xb60},
                         {'B62','B63','B64','B65','B66','B67','B6B','B6C','B6D'})
        with self.assertRaisesRegex(ValueError,'Unexpected palace'):
            sm.assemble(x.ROOT,x.ROOT/'limits',x.SHA,base,throne=True,
                        audience='promise',palace=x.c.CHECKED)

    def test_wallet_and_torch(self):
        with self.assertRaisesRegex(ValueError,'Unknown room frame on exit 3'):
            f=x.b.c.funds
            f._verify_mesen((f.ROOT/'before',x.ROOT/'after'),self.image)
        v=x.wallet(x.ROOT,self.image)
        self.assertEqual((v['snapshots'],v['room_phases']),(90,8))
        self.assertEqual(sum(row['frames']for row in v['forest']),54517)
        self.assertEqual([q['roaming']for q in v['forest']],[None]*8)

    def test_commands(self):
        v=x.commands(x.ROOT,self.image)
        self.assertEqual((v['frames'],v['calls'],v['video']),(9460,49,784))
        self.assertEqual(v['vblank_max'],32)

    def test_interfaces(self):
        v=x.journal.verify_joined(x.ROOT,self.image)
        self.assertEqual(len(v['profile']['routes']),34)
        self.assertEqual(v['journal']['selector'],123)
        self.assertEqual(v['journal']['shots'],27)
        self.assertEqual(v['journal']['rows'],18)
        self.assertEqual(x.b.camp(x.ROOT,self.image,candidate=x.SHA),dict(screens=238,joins=64))
        menus=x.b.c.check_menus(x.ROOT,self.image,candidate=x.SHA)
        self.assertEqual(sum(a['frames']for a in menus.values()),1012)

    def test_campaign(self):
        result=x.b.c.m.campaign_results(x.ROOT,self.image,candidate=x.SHA)
        self.assertEqual(result['routes']['army'],19700)
        self.assertEqual(len(result['items']),8)

    def test_saves(self):
        result=x.b.c.m.s.safety(x.ROOT/'safety',self.image,audience='promise')
        self.assertEqual(result['routing']['arrival_marks'],1752)
        self.assertEqual(result['routing']['audience_marks'],391)
        self.assertEqual(result['player']['imports'],6)
        self.assertEqual(result['saves']['reloads'],27)
        self.assertEqual(len(result['boot']),12)

    def test_margins(self):
        info=x.spells(x.ROOT/'spells',self.image)
        self.assertEqual((info['count'],info['casts'],info['distinct'],info['slots']),(116,57,42,5))
        margins={q['path']:q['margins'] for q in info['cases'] if q['cast']}
        self.assertEqual(margins['assisted/c8'],[36,37])
        self.assertEqual(margins['assisted/ad'],[24,24])
        self.assertEqual(margins['assisted/c6'],[36,31])
        self.assertEqual(margins['none'],[36,31])

    def test_stage_rejects_missing_evidence(self):
        safety={'routing':{'sha256':x.SHA},'saves':{'reloads':26}}
        partial=dict(safety=safety,sha256=x.SHA,palace=dict(sha256=x.SHA))
        with self.assertRaisesRegex(ValueError,'Incomplete Chestnut'):
            x.stage(self.image,partial)
