import json
import unittest
from tools import lotan_check as proof


class Lotan(unittest.TestCase):
    def test_replay(self):
        actual=proof.verify()
        self.assertEqual(json.loads((proof.ROOT/'results.json').read_text()),actual)
        self.assertEqual(actual['thomas'],dict(frames=137415,other_ram=1537))
        self.assertEqual(actual['palace'],84)
        self.assertEqual(actual['cpu'],dict(probes=57360,custom=10,restored=1536))
        self.assertEqual((proof.ROOT/'index.html').read_text(),proof.gallery(actual))

    def test_reserved_fallback(self):
        rows=(proof.t.FINAL/'safety/routing/selector/lookups.tsv').read_text().splitlines()
        proof.selector(rows)
        for addr in ('55 8600 8800','55 9010 9011','53 9BF0 9BFE','53 8670 8700'):
            with self.assertRaises(ValueError):
                proof.selector(['000 '+addr+' 1',*rows[1:]])

    def test_preserves_text(self):
        base=proof.t.read()
        result=proof.a.build()
        self.assertEqual(base[0x530000:0x540000],result[0x530000:0x540000])
        self.assertEqual(base[0x5dcc30:0x5dcf32],result[0x5dcc30:0x5dcf32])
        self.assertEqual(base[0x67a220:0x67a340],result[0x67a220:0x67a340])
        self.assertEqual(base[0x410000:0x413c00],result[0x410000:0x413c00])
