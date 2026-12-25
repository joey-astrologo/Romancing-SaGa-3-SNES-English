"""No-Kick control and native throne-room actions on the joined Redwood pair."""
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase, skipUnless
import json
import zlib

from tools import redwood_boss as b


class Boss(TestCase):
    def test_windows(self):
        self.assertEqual((len(b.PICTURES),len(b.DRAW),len(b.BAND)),(68,72,883))
        self.assertEqual(b._effect(69329,0x8444),"title")
        self.assertEqual(b._effect(70169,0x9aa),"cursor")
        self.assertEqual(b._effect(70922,0x98b9),"clear")
        for t,addr in ((70170,0x9aa),(70923,0x98b9),(70205,0x8688),(69329,0x914),
                       (69330,0xf432),(70169,0x86a0),(69340,0x9000)):
            with self.assertRaisesRegex(ValueError,"Unexpected work RAM"):
                b._effect(t,addr)

    def test_samples(self):
        with TemporaryDirectory()as d:
            p=Path(d)/"ram.z"
            packed=zlib.compress(bytes(range(16)))
            p.write_bytes(packed)
            self.assertEqual(list(b.stream(p,8,[30,31])),[(30,bytes(range(8))),(31,bytes(range(8,16)))])
            for altered in (packed[:-1],packed+packed):
                p.write_bytes(altered)
                with self.assertRaises(ValueError):
                    list(b.stream(p,8,[30,31]))
        before=bytes(512)
        after=bytearray(before)
        after[255:257]=b"\x02\x04"
        self.assertEqual(b.changes(before,after),{255:(0,2),256:(0,4)})

    @skipUnless((b.ROOT/"results.json").exists(),"requires private palace recordings")
    def test_pair(self):
        images=[(b.ROOT.parent/f).read_bytes()for f in ("no-kick.sfc","test.sfc")]
        result=b.verify(b.ROOT,*images)
        self.assertEqual(result,json.loads((b.ROOT/"results.json").read_text()))
        self.assertEqual((result["field"],result["boss"],result["matches"]),(24851,6684,54))
        self.assertEqual((result["transfers"],result["video"],result["singles"]),(72,68,[67468,70922]))
        self.assertEqual((result["ram"]["changed"],result["ram"]["addresses"]),(2205,236))
        self.assertEqual(result["kick"],dict(margins=[14,14],ink=127,outline=125))
        self.assertEqual(result["ram"]["categories"],dict(stack=1668,scratch=1038,title=72,cursor=2,glyph=9,clear=3))
