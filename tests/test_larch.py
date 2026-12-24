"""Regression tests on the exact combined cartridge."""
import unittest
from tools import larch as l


class Larch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root=l.ROOT/'full'
        cls.base=l.forest.ROM.read_bytes()
        cls.cart=l.combined(cls.base)

    def test_cartridge(self):
        self.assertEqual(self.cart,(self.root/'test.sfc').read_bytes())
        self.assertEqual(l.r.sha(self.cart),l.FULL)
        for offset in (0xffdc,0x40ffdc):
            self.assertEqual(int.from_bytes(self.cart[offset+2:offset+4],'little'),sum(self.cart)&65535)
        with self.assertRaises(ValueError):
            l.stage(self.base)
        with self.assertRaises(ValueError):
            l.combined(self.cart)

    def test_forest_to_palace(self):
        data=l.story(self.root)
        self.assertEqual(data['army']['battle_frames'],18347)
        self.assertEqual(data['palace']['identical_wram'],11510)
        self.assertEqual(len(data['names']),17)
        self.assertEqual(sum(len(row['pages'])for row in data['heroes'].values()),15)

    def test_controller_routes(self):
        results=l.openings(self.root)
        self.assertEqual(sum(row['inventory']['grants']for row in results.values()),22)
        report=l.camp_names(self.root,self.cart)
        self.assertEqual(report['widths']['gaps'],64)
        self.assertEqual(sorted(v['delay']for v in report['walks'].values()),[0]*4+[31]*2)

    def test_magic(self):
        x=l.spells(self.root)
        self.assertEqual(x['frames'],17715)
        self.assertEqual(len(x['cases']),18)
        self.assertEqual([v['remaining']for v in x['cases']if v['slot']=='C5'],[0]*3)

    def test_return_and_roaming(self):
        from tools import ash_roam
        info=l.encounters(self.root,self.cart)
        self.assertEqual((info['frames'],info['screens']),(54517,104))
        self.assertTrue(all(row['return_delta']==0 for row in info['cases']))
        timing=ash_roam.counts(sum(l.exits(self.root),[]))
        self.assertEqual((timing['earlier'],timing['later'],timing['neither']),(62,62,4))

    def test_panels(self):
        report=l.yew.items.cypress.verify_battles(self.root,self.cart,candidate=l.FULL)
        self.assertEqual(sum(row['data_files']for row in report.values()),988)

    def test_save_and_reader(self):
        checks=l.safety(self.root,l.yew.ash.pine.join.elm.builds(),self.cart)
        self.assertEqual(checks['routing']['slots'],3072)
        self.assertEqual(checks['routing']['arrival_marks'],1447)
        self.assertEqual(checks['saves']['reloads'],27)
