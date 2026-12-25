"""Paired tests for shared palace callers and the interface studies based on them."""
import unittest
from tools import chestnut as c, battle_shortcuts as shortcuts


class Chestnut(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.first=c.ROOT/'first'
        cls.later=c.ROOT/'exile'
        cls.image=c.exile(c.combine((c.b.TRIAL/'test.sfc').read_bytes())[1])

    def test_layers(self):
        self.assertEqual(self.image,(self.later/'test.sfc').read_bytes())
        with self.assertRaisesRegex(ValueError,'Expected Beech'):
            c.combine(self.image)
        with self.assertRaisesRegex(ValueError,'Expected exile'):
            c.interfaces((self.first/'test.sfc').read_bytes())

    def test_controller(self):
        v=c.verify(self.first,(self.first/'test.sfc').read_bytes())
        self.assertEqual(v['routing']['current'],391)
        result=c.check_exile(self.later,self.image)
        self.assertEqual(result['routing'],dict(slots=3072,bank53=1722,bank55=391,samples=229379))
        self.assertEqual((result['controller']['boss'],result['controller']['field']),(6684,24851))
        self.assertEqual(len(result['branches']),3)

    def test_name_transitions(self):
        initial=c.check_names(self.first)
        self.assertEqual(len(initial),21)
        self.assertEqual(c.check_names(self.later,candidate=c.EXILE),initial)
        self.assertEqual(c.continuity(self.later,self.first),{'B60':5704,'B61':5605,'B60-nested':5704})

    def test_steering(self):
        self.assertEqual(len(c.steering(c.ROOT/'steering')),34)
        result=c.check_profile(c.ROOT/'profile')
        self.assertEqual(len(result['values']),12)
        self.assertEqual(len(result['routes']),34)

    def test_battle_shortcuts(self):
        d=c.ROOT/'shortcuts'
        for key,rom in zip(('control','trial'),c.inputs()):
            self.assertEqual(rom,(d/key/'test.sfc').read_bytes())
        v=shortcuts.verify(d,parent=c.PROFILE,candidate=c.COMBINED)
        self.assertEqual((v['summary']['frames'],v['summary']['calls'],v['summary']['video']),(9460,49,784))

    def test_camp(self):
        self.assertEqual(c.b.camp(self.later,self.image,candidate=c.EXILE),dict(screens=238,joins=64))
