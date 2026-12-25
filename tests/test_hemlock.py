"""Combined Hemlock evidence and the approved margin threshold."""
import json
from unittest import TestCase
from tools import hemlock_preview as p, story_map

h=p.h


class Hemlock(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=h.myules.first.SOURCE.read_bytes()
        cls.trial=(h.ROOT/'test.sfc').read_bytes()
        cls.image=(p.ROOT/'test.sfc').read_bytes()

    def test_composition_and_delay(self):
        self.assertEqual(self.trial,h.build(self.base))
        self.assertEqual(self.image,h.build(self.base,early=True))
        self.assertEqual(self.image[:0x5e6cc5],self.trial[:0x5e6cc5])
        self.assertEqual(self.image[0x5e6cfd:],self.trial[0x5e6cfd:])
        self.assertNotEqual(self.image,self.trial)
        with self.assertRaisesRegex(ValueError,'Expected Dogwood'):
            h.build(self.trial)

    def test_chase_and_gate(self):
        joined=h.myules.verify(p.ROOT/'town',candidate=p.SHA)
        self.assertEqual(joined['frames'],81280)
        self.assertEqual(joined['pictures'],123)
        stage=h.palace()
        self.assertEqual(stage['pictures'],88)
        self.assertEqual(stage['routing'],joined['routing'])

    def test_only_unassisted_visits(self):
        data=json.loads((story_map.ROOT/'hemlock/records.json').read_text())
        self.assertEqual(data['sha256'],p.SHA)
        self.assertEqual([data['stats'][k]for k in ('records','scripts','observed','both')],[298,92,90,48])
        rows=data['events']
        for event,frame in ((0x4cd,19931),(0x4d1,20109),(0x8be,19651),(0x8ce,19814),(0x8d3,19669),
                            (0x8d5,19671),(0x8d6,19914),(0x8d7,19915),(0x8cf,20139)):
            self.assertEqual(rows[event]['seen'],{'katarina':frame})
        for event in (0x8d4,0x8d8,0x8d9,0x8da,0x8db):
            self.assertEqual(rows[event]['seen'],{})
        with self.assertRaisesRegex(ValueError,'Assisted Myules'):
            story_map.visits(p.ROOT,p.ROOT,p.SHA,(),town=[p.ROOT/'town/second/0/field.tsv'])

    def test_dart_timing(self):
        v=p.hemlock_actions.verify(p.ROOT/'actions',self.image)
        self.assertEqual((v['sylvan']['actions'],v['sylvan']['snapshots']),(18,40))
        self.assertEqual(v['sylvan']['margins'],[14,15])
        self.assertEqual(v['faye']['margins'],[17,17])
        self.assertEqual(v['sylvan']['mesen']['sylvan'],-2)
        self.assertEqual(v['faye']['mesen']['delta'],0)
        self.assertEqual(v['monika']['frames'],35900)

    def test_approved_cutoff(self):
        history=p.matrix.verify(h.g.FINAL/'spells',candidate=h.g.GATE)
        self.assertEqual(p.margins(history),dict(centered=14,preserved=28))
        item=next(v for v in history['cases']if v['cast'] and v['name']=='Sunshine')
        item['margins']=(36,26)
        with self.assertRaisesRegex(ValueError,'Unbalanced spell'):
            p.margins(history)
        item['margins']=(34,33)
        with self.assertRaisesRegex(ValueError,'Sunshine moved'):
            p.margins(history)

    def test_imports_and_item_routes(self):
        results=h.g.m.campaign_results(p.ROOT,self.image,candidate=p.SHA)
        self.assertEqual((results['routes']['army'],len(results['items'])),(19700,8))
        safety=h.g.m.s.safety(p.ROOT/'safety',self.image,audience='myules')
        self.assertEqual((len(safety['boot']),safety['saves']['reloads'],safety['player']['imports']),(12,27,6))
        self.assertEqual(safety['routing']['arrival_marks'],2023)
        self.assertEqual(safety['routing']['audience_marks'],391)
        self.assertEqual(len(h.g.wallet(p.ROOT,self.image,candidate=p.SHA)['forest']),8)

    def test_natural_encounters(self):
        exits=h.exits()
        self.assertEqual({k:v['same']for k,v in exits.items()},{0:61,5:106,6:120})
        self.assertEqual(sum(v['neither']for v in exits.values()),73)
        self.assertEqual(sum(v['earlier']+v['later']for v in exits.values()),0)

    def test_reports_and_staging(self):
        report=json.loads((p.ROOT/'results.json').read_text())
        report['exits']={int(k):v for k,v in report['exits'].items()}
        self.assertEqual(p.gallery(report),(p.ROOT/'index.html').read_text())
        self.assertEqual(self.image,p.TARGET.read_bytes())
        self.assertEqual(report['margins'],p.margins(p.matrix.verify(p.ROOT/'spells',candidate=p.SHA)))
        report['town']['pictures']-=1
        with self.assertRaisesRegex(ValueError,'Incomplete Hemlock'):
            p.stage(self.image,report)
