"""Pin the B66 and B62 controls, name punctuation and unchanged Khalid route."""
import json
import unittest
from tools import throne_hair as h


class ThroneHair(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if h.SOURCE.exists():
            cls.base=h.SOURCE.read_bytes()
        else:
            cls.base=h.f.build(h.f.SOURCE.read_bytes())
        cls.info=h.compile_event(cls.base)
        cls.image=h.build(cls.base)

    def test_dialogue_controls(self):
        hair,reply=h.source()
        self.assertEqual(self.base[0x3cd64c:0x3cd665],hair)
        self.assertEqual(self.base[0x3cd58a:0x3cd59d],reply)
        self.assertEqual(self.image[h.START:h.START+7],bytes.fromhex("4a074a072b2024"))
        self.assertEqual(self.image[self.info["motion"]:self.info["motion"]+8],hair[-8:])
        self.assertEqual(self.image[self.info["hold"]:0x555d88],reply[5:])
        self.assertEqual(self.image[self.info["hold"]-15:self.info["hold"]],bytes.fromhex("4e0150")*5)
        self.assertEqual(self.info["bits"][:318],h.f.k.s.f.bitmap(self.base))
        self.assertEqual(self.info["bits"],h.f.k.s.f.bitmap(self.image))
        self.assertEqual(len(self.info["bits"]),331)

    def test_guarded_edits(self):
        self.assertEqual(h.r.sha(self.image),h.SHA)
        restored=bytearray(self.image)
        for lo,hi in h.AREAS:
            self.assertNotEqual(restored[lo:hi],self.base[lo:hi])
            restored[lo:hi]=self.base[lo:hi]
        self.assertEqual(h.a.army.prev.inventory_heading.checksum(restored),self.base)
        for event,slot in ((0xb66,(0x5d20,0x55,0x5d5d)),(0xb62,(0x5d5d,0x55,0x5d88))):
            self.assertEqual(h.a.event_direct.SLOT.unpack_from(self.image,h.f.TABLE+5*event),slot)
        self.assertEqual(self.image[0x557700:0x5577c7],self.base[0x557700:0x5577c7])
        self.assertEqual(self.image[0x555200:0x555d20],self.base[0x555200:0x555d20])
        with self.assertRaisesRegex(ValueError,"Expected farewell"):
            h.build(self.image)
        for addr in (0x3cd58a,0x3cd64c,0x541ba4):
            wrong=bytearray(self.base)
            wrong[addr]^=1
            with self.assertRaises(ValueError):
                h.compile_event(wrong)
        wrong=bytearray(self.base)
        wrong[0x557b9d]^=1
        with self.assertRaisesRegex(ValueError,"keyboard"):
            h.clone(wrong)

    @unittest.skipUnless((h.ROOT/"final/results.json").exists(),"Requires private hair recordings")
    def test_assisted_and_natural_evidence(self):
        root=h.ROOT/"final"
        report=h.verify(root,self.base,self.image)
        self.assertEqual(report,json.loads((root/"results.json").read_text()))
        self.assertEqual(h.gallery(root,report),(root/"index.html").read_text())
        self.assertEqual(report["routing"],dict(slots=3072,prior=1662,current=331,samples=229379))
        self.assertEqual(report["controller"],dict(field=24851,boss=6684,pictures=54))
        self.assertEqual(len(report["edits"]),18)
        for key,trace in report["branches"].items():
            self.assertEqual(trace["ink"],[236,967,220])
            self.assertEqual(trace["trial"]["depth"],3 if key=="B60-nested" else 2)
            for field in ("wait","reply","next"):
                self.assertEqual(trace["trial"][field],trace["control"][field])
        for label,evidence in report["edits"].items():
            self.assertEqual(len(evidence["timing"]["live"]),2 if len(label.split("-")[-1])==1 else 1)
        rows=h.read(root/"B60-nested-W",h.SHA,"B60-nested")
        rows[76340-h.t.ENTRY][8]="2"
        with self.assertRaisesRegex(ValueError,"name dispatch"):
            h.speech(rows,"B60-nested",self.info,"W")
