import json
import re
import unittest
from unittest.mock import patch
from tools import orchid_staff as s, orchid_staff_check as proof


class Staff(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=s.a.read()
        cls.info=s.event(cls.base)
        cls.out=proof.verify()

    def test_exact_palace_scripts(self):
        self.assertEqual(set(self.info['events']),{0x444,0x445,0x446,0x447,0x449,0x44a,0x44e,0x450})
        self.assertEqual(set(s.RECORDS),{52270,52274,52289,52313,52324,52326,52328,52332,52365,52372,52431,52454})
        self.assertEqual(self.out['markers'],174)
        self.assertEqual(self.out['cpu'],dict(selectors=3072,markers=534,branches=276,bank=74184))
        self.assertEqual(self.out['sha'],s.SHA)
        self.assertEqual(len(self.info['edits']),16)

    def test_guard_native_and_source(self):
        for addr in (0x3b1cc9,0x382d21,0x67a330,0x69a601):
            bad=bytearray(self.base)
            bad[addr]^=1
            with self.subTest(addr=addr),self.assertRaises(ValueError):
                s.source(bytes(bad))
        with patch.dict(s.PAGES,{52313:(('I wonder...',),)}),self.assertRaisesRegex(ValueError,'Steam'):
            s.source(self.base)
        with self.assertRaisesRegex(ValueError,'Expected Anemone'):
            s.build((s.FINAL/'test.sfc').read_bytes())

    def test_checkpoints(self):
        for n in proof.u.STATES:
            self.assertEqual(proof.u.state(n).read_bytes(),(s.ROOT/'repro'/proof.u.STATES[n][0]/f's{n}.bin').read_bytes())

    def test_paired_controller_and_fixtures(self):
        cases=self.out['visits']
        self.assertEqual((len(cases),self.out['frames'],self.out['screens']),(17,13095,[43,57]))
        for k in proof.NAMES:
            self.assertEqual(cases[k]['exit'],138182)
            self.assertEqual(cases[k]['extra_input'],[137876,137877,137878,138026,138027,138028])
        self.assertEqual(cases['I']['widths']['52289.1'],[149,102,69])
        self.assertEqual(cases['WWWWWWWW']['widths']['52289.1'],[149,102,136])
        for k in proof.CHOICES:
            self.assertEqual(cases[k]['exit'],138270 if k=='cancel'else 138110)
            self.assertEqual(cases[k]['widths']['52326.1'],[121])
            self.assertEqual(cases[k]['extra_input'],[])

    def test_gallery(self):
        root=s.FINAL
        html=(root/'index.html').read_text()
        self.assertEqual(json.loads((root/'results.json').read_text()),self.out)
        paths=re.findall(r'(?:src|href)="([^"]+)"',html)
        self.assertGreaterEqual(len(set(paths)),43)
        for path in paths:
            if not path.startswith('#'):
                self.assertTrue((root/path).is_file(),path)
