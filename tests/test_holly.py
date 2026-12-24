"""Check the shared forest clause and normal controller approach to Loanne."""
import unittest
from tools import holly as h


class Holly(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root=h.ROOT/'paired'
        cls.image=h.build((h.larch.ROOT/'full/test.sfc').read_bytes())

    def test_build(self):
        self.assertEqual(h.r.sha(self.image),h.SHA)
        self.assertEqual(self.image,(self.root/'test.sfc').read_bytes())
        with self.assertRaises(ValueError):
            h.build(self.image)

    def test_all_six(self):
        data=h.forest(self.root,self.image)
        self.assertEqual(sum(data['routes'].values()),189)
        self.assertEqual(data['campaign']['army'],19700)
        self.assertEqual(data['slow']['after']['waits'][-1][-1],23550)
        self.assertEqual((data['frames'],data['panels']),(54517,104))

    def test_palace(self):
        scene=h.reunion(self.root)
        self.assertEqual(scene['idle'],62816)
        self.assertEqual(len(scene['edits']),17)
        self.assertEqual(len(scene['stops']),8)

    def test_all_21(self):
        spells=h.magic_panels(self.root)
        self.assertEqual((len(spells['rows']),spells['frames']),(30,28944))
