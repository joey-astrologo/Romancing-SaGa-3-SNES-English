"""Tests on a single Loanne gate and Wind Dart image."""
import json
from unittest import TestCase
from tools import dogwood_preview as p, battle_response_items as wind, story_map, rowan_build


class DogwoodPreview(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.image=(p.ROOT/'test.sfc').read_bytes()

    def test_rebuild(self):
        self.assertEqual(self.image,p.build())
        with self.assertRaisesRegex(ValueError,'Unrecognized enemy slots'):
            p.g.gate_images(self.image)

    def test_combat_positions(self):
        v=p.g.panels(p.ROOT,candidate=p.SHA)
        self.assertEqual(v['commands'],dict(frames=9460,calls=49,video=784))
        self.assertEqual([row['clocks']for row in v['rows']],[0,0,19994])
        third=wind.wind(p.ROOT/'actions',parent=p.g.BASELINE,candidate=p.SHA)
        self.assertEqual((third['name'],third['actor'],third['frames']),('Wind Dart','15B5',5770))
        self.assertEqual(third['margins'],v['rows'][1]['margins'])
        with self.assertRaisesRegex(ValueError,'Unexpected cartridge'):
            p.g.panels(p.ROOT,candidate=p.g.SHA)

    def test_gate_story(self):
        v=p.gate.verify_joined()
        self.assertEqual(v['actor']['pictures'],99)
        self.assertEqual(v['gate']['routing'],dict(slots=3072,bank53=1832,bank55=391,samples=229379))
        self.assertEqual(v['gate']['steam'],50768)
        self.assertEqual(v['gate']['katarina']['field'],18940)
        result=story_map.assemble(p.ROOT,p.ROOT/'extra',p.SHA,
                    story_map.script_progress.translated(rowan_build.build()),throne=True,
                    audience='gate',palace=p.ROOT/'palace')
        self.assertEqual(result,json.loads((story_map.ROOT/'dogwood-gate/records.json').read_text()))
        self.assertEqual(tuple(result['stats'][key]for key in ('records','scripts','observed','both')),
                         (282,79,75,40))
        self.assertEqual([r[0]for r in result['events'][0x496]['translated']],[50768])
        self.assertFalse(result['events'][0x494]['translated'])
        self.assertFalse(result['events'][0xb6e]['seen'])

    def test_first_fight_and_map_return(self):
        v=p.g.wallet(p.ROOT,self.image,candidate=p.SHA)
        self.assertEqual(v['snapshots'],90)
        self.assertEqual(sum(row['frames']for row in v['forest']),54517)
        self.assertTrue(all(row['roaming']is None for row in v['forest']))

    def test_character_names(self):
        self.assertEqual(p.g.b.camp(p.ROOT,self.image,candidate=p.SHA),dict(screens=238,joins=64))
        result=p.g.b.c.check_menus(p.ROOT,self.image,candidate=p.SHA)
        self.assertEqual(sum(x['frames']for x in result.values()),1012)

    def test_exit_times(self):
        matched=p.g.gate_exits()
        self.assertEqual({i:v['same']for i,v in matched.items()},{0:61,5:106,6:120})
        self.assertEqual(sum(v['neither']for v in matched.values()),73)
        self.assertEqual(sum(v['earlier']+v['later']for v in matched.values()),0)

    def test_route_and_saves(self):
        m=p.g.m
        story=m.campaign_results(p.ROOT,self.image,candidate=p.SHA)
        self.assertEqual(story['routes']['army'],19700)
        self.assertEqual(len(story['items']),8)
        safety=m.s.safety(p.ROOT/'safety',self.image,audience='gate')
        self.assertEqual(len(safety['boot']),12)
        self.assertEqual(safety['saves']['reloads'],27)
        self.assertEqual(safety['routing']['arrival_marks'],1832)
        self.assertEqual(safety['player']['imports'],6)

    def test_spell_matrix(self):
        result=p.matrix.verify(p.ROOT/'spells',candidate=p.SHA)
        v=result['summary']
        self.assertEqual((v['distinct'],v['count'],v['casts'],v['slots']),(42,116,57,5))
        self.assertEqual(v['frames']+v['extra_frames'],140260)
        for case in result['cases']+result['extra']:
            if case['cast']:
                left,right=case['margins']
                if int(case['slot'],16) in p.matrix.titles.LABELS:
                    self.assertIn(right-left,(0,1))
                else:
                    self.assertLess(abs(left-right),10)
                if case['name']=='Sunshine':
                    self.assertEqual((left,right),(36,31))
