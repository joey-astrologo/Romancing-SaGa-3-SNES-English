"""Keep the previous two custom-name failures as controls for the new reader."""
import unittest
from tools import sycamore as s


class Sycamore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=s.ROOT/'guard'
        cls.im=s.guarded()

    def test_parent_and_guards(self):
        first=(s.ROOT/'first/test.sfc').read_bytes()
        fixed=(s.ROOT/'fixed/test.sfc').read_bytes()
        self.assertEqual(s.keyboard(first),fixed)
        self.assertEqual(s.punctuation(fixed),self.im)
        self.assertEqual(self.im,(self.d/'test.sfc').read_bytes())
        with self.assertRaisesRegex(ValueError,'punctuation path'):
            s.punctuation(self.im)

    def test_negative_controls(self):
        for label,path in [('first','sarah/Luna'),('fixed','monika/WWWWWWWW')]:
            ref=s.h.ROOT/'actor/camp'/path
            early=s.ROOT/label/'camp'/path
            self.assertNotEqual((ref/'states.z').read_bytes(),(early/'states.z').read_bytes())
            with self.assertRaisesRegex(ValueError,'Changed timing'):
                s.check_camp(s.ROOT/label,(s.ROOT/label/'test.sfc').read_bytes())

    def test_custom_names(self):
        v=s.check_camp(self.d,self.im)
        self.assertEqual(v['joins'],64)
        self.assertEqual(sum(row['screens']for row in v['routes'].values()),238)
        for path in v['routes']:
            for file in ('states.z','core.json','trace.tsv','end.png'):
                self.assertEqual((self.d/'camp'/path/file).read_bytes(),
                                 (s.h.ROOT/'actor/camp'/path/file).read_bytes())

    def test_thanks(self):
        v=s.story(self.d,self.im,candidate=s.PUNCT)
        self.assertEqual(v['dialogue']['boss'],6684)
        self.assertEqual(v['dialogue']['field'],23451)
        self.assertEqual(v['probes'],dict(slots=3072,prior=1662,current=128,samples=229379))
        self.assertEqual(len(v['names']),13)

    def test_clock(self):
        v=s.compare_clock(self.d,self.im)
        self.assertEqual(v['phases']['separate'],[])
        self.assertEqual(len(v['phases']['identical'])+len(v['phases']['whole']),76)

    def test_forest(self):
        self.assertEqual(s.h.laurel.encounters(self.d,s.PUNCT),dict(frames=54517,panels=104))

    def test_safety(self):
        v=s.safety(self.d/'safety',self.im)
        self.assertEqual(len(v['boot']),12)
        self.assertEqual(v['saves'],dict(writes=9,reloads=27,screens=171,overwrite_pairs=1,three_file_restarts=6))
        self.assertEqual(v['player']['imports'],6)
        self.assertEqual(v['routing']['audience_marks'],128)
        self.assertEqual(v['routing']['probes']+v['routing']['arrival_probes'],473605)

    def test_routes(self):
        v=s.verify_routes(self.d,self.im)
        self.assertEqual(v['army'],19700)
        self.assertEqual(v['campaign']['rows'],49130)
        self.assertEqual(v['palace']['idle'],62816)

    def test_spells_and_items(self):
        v=s.h.spells(self.d/'routes',candidate=s.PUNCT)
        self.assertEqual((v['commands'],len(v['cases']),v['frames']),(36,45,48241))
        self.assertEqual(len(s.h.h.larch.yew.items.cypress.verify_battles(self.d,self.im,candidate=s.PUNCT)),8)

    def test_menu(self):
        v=s.menu_results(self.d,self.im)
        self.assertEqual(sum(row['frames']for row in v.values()),1012)
        self.assertEqual(sum(row['states']for row in v.values()),7623)
        with self.assertRaisesRegex(ValueError,'selector image'):
            s.selector.verify_menu(self.d/'menus',self.im,'skills')
