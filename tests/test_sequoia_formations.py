from unittest import TestCase
from tools import sequoia_formations as t


class SequoiaFormationTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source=t.source()
        cls.overlay=t.apply(cls.source)
        cls.fixed=t.repair(cls.overlay)

    def test_assembly(self):
        self.assertEqual(t.r.sha(self.overlay),t.SHA)
        self.assertEqual(t.r.sha(self.fixed),t.FIXED)
        self.assertEqual(t.check_overlay(self.overlay),self.source)
        self.assertEqual(t.repair_edits(self.overlay),[(0x5da369,bytes.fromhex('a5d829ff003a3ad0e5'))])
        with self.assertRaises(ValueError):
            t.apply(self.overlay)
        with self.assertRaises(ValueError):
            t.repair(self.source)
        with self.assertRaises(ValueError):
            t.repair(self.fixed)

    def test_conflicts(self):
        for addr in (0x2e71b,0x17e5b8,0x3d0000,0x5da369,0x5a7440):
            damaged=bytearray(self.source)
            damaged[addr]^=1
            with self.assertRaises(ValueError):
                t.edits(damaged)

    def test_observed_digit(self):
        a=t.guard(t.ROOT/'count/stale',self.overlay)
        b=t.guard(t.ROOT/'count/fixed',self.fixed)
        self.assertEqual(a,b)
        self.assertEqual(len(a),6)
        self.assertTrue(all(line.endswith('02 6E02')for _,line in a))

    def test_sequoia(self):
        for folder,rom,fixed in [('joined',self.overlay,False),('fixed',self.fixed,True)]:
            report=t.verify(t.ROOT/folder,rom)
            self.assertEqual(report['corrected'],fixed)
            forms=report['formations']
            self.assertEqual(sum(v['states'] for v in forms.values()),22888)
            self.assertEqual(forms['n6']['choices'],list(range(11)))
            skills=report['skills']
            self.assertEqual(skills['equipment']['corrected_frames'],(2940,3120,3180) if fixed else ())
            self.assertEqual(skills['direct']['corrected_frames'],())
            self.assertEqual(sum(v['states'] for v in skills.values()),5362)
