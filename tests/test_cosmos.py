import json
import unittest
from tools import cosmos as c, cosmos_check as qc


class Cosmos(unittest.TestCase):
    def test_readers(self):
        self.assertEqual(qc.verify(),json.loads((qc.ROOT/'results.json').read_text()))

    def test_reserved(self):
        b=c.n.read()
        spans=c.free(b)
        self.assertEqual(sum(y-x for x,y in spans),63192)
        self.assertIn((0x753c80,0x755258),spans)
        self.assertIn((0x759828,0x75ada0),spans)
        for points in ((0x750100,),(0x753c80,0x753c80),(0x760000,)):
            with self.assertRaises(ValueError):
                c.edits(b,points)

    def test_mask(self):
        b=c.n.read()
        changes=dict(c.edits(b,[0x753c80,0x75982f]))
        self.assertEqual(changes[c.LOW][0x3c80//8],1)
        self.assertEqual(changes[c.HIGH][0x1828//8],128)
        trial=c.q.yew.join(b,b,changes.items())
        c.p.check_reader(trial)
        wrong=bytearray(trial)
        wrong[c.CODE+4]^=1
        with self.assertRaisesRegex(ValueError,'Cosmos'):
            c.p.check_reader(wrong)
