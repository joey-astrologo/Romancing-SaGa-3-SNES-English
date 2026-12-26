import json
import re
import unittest
from unittest.mock import patch
from tools import taftan_square as s,taftan_square_check as check


class TaftanSquare(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=s.n.read()
        cls.result=check.verify()
        cls.info=s.event(cls.base)

    def test_ordinary_and_royal(self):
        ordinary=s.event(self.base,names=False)
        self.assertEqual(set(ordinary['events']),{0x45f,0x460,0x462,0x463,0x464})
        self.assertEqual(ordinary['calls'],[])
        self.assertEqual(s.r.sha(s.build(self.base,names=False)),s.PLAIN)
        self.assertEqual(set(self.info['events']),set(range(0x459,0x465)))
        self.assertEqual(len(self.info['calls']),9)
        self.assertEqual(len(self.info['marks']),437)
        self.assertEqual(len(set(s.RECORDS)),14)
        self.assertNotIn(48861,s.RECORDS)
        self.assertTrue(set(ordinary['edits']).issubset(self.info['edits']))

    def test_guards_and_text(self):
        for pos in (0x3b218b,0x3b22f9,0x382880):
            image=bytearray(self.base)
            image[pos]^=1
            with self.assertRaises(ValueError):
                s.source(bytes(image))
        image=bytearray(self.base)
        image[s.TABLE]^=1
        with self.assertRaisesRegex(ValueError,'storage used'):
            s.dispatch(bytes(image),self.info)
        with patch.dict(s.PAGES,{48853:(('Lord Mikhail?',),)}),self.assertRaisesRegex(ValueError,'English mismatch'):
            s.source(self.base)

    def test_guards_in_mesen(self):
        self.assertEqual(self.result['cpu'],dict(branches=276,bank=74184,guard=2502,hits=45,prior=4713,
                                                 selectors=3072,added=437,total=1499))

    def test_controller_and_names(self):
        out=self.result
        self.assertEqual((out['visits'],out['unassisted'],out['screens'],out['frames']),(32,8,95,35149))
        self.assertEqual(out['cases']['462']['added'],[225788,225789,225790])
        self.assertEqual(out['cases']['462']['exit'],225974)
        self.assertEqual(out['cases']['wide-461']['widths'][1],[106,103,78,102])
        self.assertEqual(out['cases']['royal-5-WWWWWWWW']['widths'][0],[151,116,156])
        self.assertEqual(out['cases']['royal-6-WWWWWWWW']['widths'][0],[115,152,156])
        self.assertEqual(out['cases']['silence']['exit'],224450)

    def test_gallery(self):
        self.assertEqual(json.loads((s.FINAL/'results.json').read_text()),self.result)
        paths=set(re.findall(r'(?:href|src)="([^"]+)"',(s.FINAL/'index.html').read_text()))
        self.assertGreater(len(paths),75)
        for path in paths:
            if not path.startswith('#'):
                self.assertTrue((s.FINAL/path).is_file(),path)
