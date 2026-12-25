"""Preserve B6B's live references, pauses, and the two actor positions."""
import json
import unittest
from tools import throne_exile as x


class ThroneExile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=x.SOURCE.read_bytes() if x.SOURCE.exists() else x.c.build(x.c.SOURCE.read_bytes())
        cls.info=x.compile_event(cls.base)
        cls.image=x.build(cls.base)

    def test_words_and_control_path(self):
        self.assertEqual(x.source(),self.base[0x3cd6e7:0x3cd741])
        self.assertEqual(self.info["returns"],[0x537747,0x537792])
        self.assertEqual(self.info["stops"],[0x5376ca,0x537747,0x5377a5])
        self.assertTrue(all(self.image[q]==0x2c for q in self.info["stops"]))
        self.assertEqual([self.image[q-2:q]for q in self.info["returns"]],[b"\x3a\x10",b"\x3b\x08"])
        self.assertEqual(self.info["script"][-9:],x.source()[-9:])
        self.assertEqual(self.info["bits"][:1662],x.markers(self.base))
        self.assertEqual(self.info["bits"],x.markers(self.image))
        self.assertEqual(x.f.k.s.f.bitmap(self.base),x.f.k.s.f.bitmap(self.image))
        self.assertEqual(x.a.event_direct.SLOT.unpack_from(self.image,x.SLOT),(0x7680,0x53,0x77af))

    def test_boundaries(self):
        self.assertEqual(x.r.sha(self.image),x.SHA)
        restored=bytearray(self.image)
        for lo,hi in x.AREAS:
            self.assertNotEqual(restored[lo:hi],self.base[lo:hi])
            restored[lo:hi]=self.base[lo:hi]
        self.assertEqual(x.a.army.prev.inventory_heading.checksum(restored),self.base)
        self.assertEqual(self.image[0x53600e:0x536074],self.base[0x53600e:0x536074])
        self.assertEqual(self.image[0x537680:0x5377af],self.info["script"])
        self.assertEqual(self.image[0x537c00:0x537e80],self.info["masks"])
        for addr in (x.SLOT,0x555d85,0x3cd6e7,0x540ed0):
            damaged=bytearray(self.base)
            damaged[addr]^=1
            with self.assertRaises(ValueError):
                x.compile_event(damaged)
        with self.assertRaisesRegex(ValueError,"Expected B63"):
            x.build(self.image)

    @unittest.skipUnless((x.ROOT/"evidence/results.json").exists(),"Requires private exile replays")
    def test_controller_and_branch_pairs(self):
        root=x.ROOT/"evidence"
        report=x.verify(root,self.base,self.image)
        self.assertEqual(report,json.loads((root/"results.json").read_text()))
        self.assertEqual(x.gallery(root,report),(root/"index.html").read_text())
        self.assertEqual(report["controller"],dict(field=24851,boss=6684,pictures=54))
        self.assertEqual(report["routing"],dict(slots=3072,bank53=1722,bank55=391,samples=229379))
        for key,v in report["branches"].items():
            self.assertEqual(v["ink"],[3632,5100,5563]if key=="B61"else[1020,2488,2951])
            self.assertEqual(v["control"]["next"],v["trial"]["next"])
            self.assertEqual(v["trial"]["depth"],3 if key=="B60-nested"else 2)
            self.assertEqual(v["trial"]["live"],[77832,78023])
        rows=x.h.read(root/"B60-nested-trial",x.SHA,"B60-nested",stamps=x.STAMPS)
        rows[78023-x.t.ENTRY][9]="ffffffffffffffff"
        with self.assertRaisesRegex(ValueError,"Bad live reference"):
            x.speech(rows,"B60-nested",self.info)
