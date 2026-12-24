"""Check the approved name and combined private cartridge, with the failed transfer kept separate."""
import unittest
from tools import laurel as l


class Laurel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root=l.ROOT/'clean'
        cls.image=l.build()

    def test_costs_excluded(self):
        failed=l.costs_trial()
        self.assertEqual(l.r.sha(failed),l.COSTS_TRIAL)
        self.assertEqual(self.image[0x5f4af:0x5f4b3],bytes.fromhex('22006345'))
        with self.assertRaisesRegex(ValueError,'Expected exact Laurel'):
            l.stage(failed)
        self.assertEqual(self.image,(self.root/'test.sfc').read_bytes())
        self.assertEqual(l.r.sha(self.image),l.SHA)

    def test_all_openings_under_test(self):
        v=l.story(self.root,self.image)
        self.assertEqual(v['joins'],64)
        self.assertEqual(sum(x['screens']for x in v['forest'].values()),189)
        self.assertEqual(v['campaign']['army'],19700)
        self.assertEqual(v['palace']['idle'],62816)
        self.assertEqual(v['encounters'],dict(frames=54517,panels=104))

    def test_spells_and_items(self):
        spells=l.holly.magic_panels(self.root,candidate=l.SHA)
        self.assertEqual(spells['frames'],28944)
        self.assertEqual(spells['previous']+len(spells['rows'])//3,21)
        items=l.holly.larch.yew.items.cypress.verify_battles(self.root,self.image,candidate=l.SHA)
        self.assertEqual(sum(x['data_files']for x in items.values()),988)

    def test_reader_and_reload(self):
        results=l.holly.safety(self.root,self.image,candidate=l.SHA)
        self.assertEqual(results['routing']['arrival_marks'],1499)
        self.assertEqual(results['saves']['reloads'],27)
