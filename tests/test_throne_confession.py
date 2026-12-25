"""Check the live item, script limits, and all three B63 comparisons."""
import json
import unittest
from tools import throne_confession as c


class ThroneConfession(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=c.SOURCE.read_bytes() if c.SOURCE.exists() else c.h.build(c.h.SOURCE.read_bytes())
        cls.info=c.compile_event(cls.base)
        cls.image=c.build(cls.base)

    def test_item_and_script(self):
        self.assertEqual(self.base[0x3cd59d:0x3cd5fd],c.source())
        self.assertEqual(self.image[0x555d83:0x555d88],bytes.fromhex("4010344f1d"))
        resume=self.info["resume"]
        self.assertEqual(self.image[resume-2:resume],b"\x3a\x10")
        self.assertEqual(self.info["stops"],[0x555dfb,0x555eb7])
        self.assertEqual([self.image[v]for v in self.info["stops"]],[0x2c,0x2c])
        self.assertEqual(self.info["bits"][:331],c.f.k.s.f.bitmap(self.base))
        self.assertEqual(self.info["bits"],c.f.k.s.f.bitmap(self.image))
        self.assertEqual(len(self.info["bits"]),391)
        self.assertEqual(self.image[0x557680:0x557700]+self.image[0x557f00:0x558000],self.info["masks"])
        self.assertEqual(c.a.event_direct.SLOT.unpack_from(self.image,c.SLOT),(0x5d90,0x55,0x5eb8))

    def test_reserved_areas(self):
        self.assertEqual(c.r.sha(self.image),c.SHA)
        restored=bytearray(self.image)
        for lo,hi in c.AREAS:
            self.assertNotEqual(restored[lo:hi],self.base[lo:hi])
            restored[lo:hi]=self.base[lo:hi]
        self.assertEqual(c.a.army.prev.inventory_heading.checksum(restored),self.base)
        for addr in (0x555d85,0x3cd59d,0x541bb2,c.SLOT):
            damaged=bytearray(self.base)
            damaged[addr]^=1
            with self.assertRaises(ValueError):
                c.compile_event(damaged)
        with self.assertRaisesRegex(ValueError,"Expected B66"):
            c.build(self.image)

    @unittest.skipUnless((c.ROOT/"evidence/results.json").exists(),"Requires private confession evidence")
    def test_recordings(self):
        root=c.ROOT/"evidence"
        report=c.verify(root,self.base,self.image)
        self.assertEqual(json.loads((root/"results.json").read_text()),report)
        self.assertEqual((root/"index.html").read_text(),c.gallery(root,report))
        self.assertEqual(report["routing"],dict(slots=3072,prior=1662,current=391,samples=229379))
        self.assertEqual(report["controller"],dict(field=24851,boss=6684,pictures=54))
        for key,trace in report["branches"].items():
            self.assertEqual(trace["ink"],[1880,2612])
            self.assertEqual(trace["trial"]["next"],77507 if key=="B61"else 77606)
            self.assertEqual(trace["trial"]["depth"],3 if key=="B60-nested"else 2)
            self.assertEqual(len(trace["trial"]["live"]),1)
            self.assertEqual(len(trace["control"]["live"]),3)
        rows=c.h.read(root/"B61-trial",c.SHA,"B61",stamps=c.STAMPS)
        rows[76937-c.t.ENTRY][9]="8300000000000000"
        with self.assertRaisesRegex(ValueError,"Bad name or item"):
            c.speech(rows,"B61",self.info)
