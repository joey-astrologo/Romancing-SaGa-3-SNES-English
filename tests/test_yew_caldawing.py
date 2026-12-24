"""Keep the second-depth monster name, shared Rumors path and both army battles."""
import json
import unittest

from tools import yew_caldawing as a


class Caldawing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=a.SOURCE.read_bytes() if a.SOURCE.exists() else a.rumors.build(a.rumors.ROM.read_bytes())
        cls.trial=a.build(cls.base)
        cls.info=a.compile_events()

    def test_source_and_name(self):
        self.assertEqual([" ".join(page) for page in a.PAGES],[
            "Never thought I'd see a Caldawing in a place like this...",
            "Those rumors about the Abyss Gates opening",
            "after the Rise of Morastrum.",
            "There might be some truth in them after all."])
        self.assertEqual(self.trial[a.START:a.START+3],bytes.fromhex('4010df'))
        resume=self.info["resume"]
        self.assertEqual(resume,0x53582d)
        self.assertEqual(self.trial[resume-3:resume],bytes.fromhex("4f1210"))
        self.assertEqual(self.info["masks"],a.army.name_window.default_masks(
            "Caldawing in a place",a.army.batch.FONT,7))
        self.assertEqual(self.trial[0x536200:0x5363c0],self.info["masks"])

    def test_shared_branch(self):
        self.assertEqual(self.trial[0x535000:a.SHARED],self.base[0x535000:a.SHARED])
        self.assertEqual(self.trial[a.SHARED-2:a.SHARED],b"\x4e\x23")
        self.assertEqual(self.trial[a.SHARED:a.SHARED+35],self.info["shared"])
        self.assertEqual(self.info["waits"],[0x535471,0x535868,0x535898,0xfc2462])
        self.assertEqual(self.trial[self.info["limit"]-2:self.info["limit"]+1],bytes.fromhex("464624"))
        slot=a.rumors.a.event_direct.SLOT
        self.assertEqual(slot.unpack_from(self.trial,a.SLOT-5),(0x5400,0x53,0x5494))
        self.assertEqual(slot.unpack_from(self.trial,a.SLOT),(0x5800,0x53,0x58e4))
        self.assertEqual(self.trial[0x3a5b41:0x3a5b43],bytes.fromhex("d0c1"))
        self.assertEqual(self.trial[0x3a5b04:0x3a5b08],bytes.fromhex("5c006053"))
        self.assertEqual(self.trial[0x451000:0x451010],self.base[0x451000:0x451010])

    def test_only_approved_overlay(self):
        self.assertEqual(a.r.sha(self.trial),a.SHA)
        with self.assertRaisesRegex(ValueError,"Expected Yew Rumors"):
            a.build(self.trial)
        restored=bytearray(self.trial)
        self.assertEqual(len(self.info["bits"]),52)
        self.assertEqual(sum(addr<a.START for addr in self.info["bits"]),7)
        for pc in self.info["bits"]:
            byte,bit=divmod(pc-0x530000,8)
            self.assertTrue(0xa8e<=byte<=0xa91 or 0xb00<=byte<0xc00)
            self.assertTrue(restored[0x540000+byte]&(1<<bit))
            restored[0x540000+byte]^=1<<bit
        for lo,hi in ((a.SLOT,a.SLOT+5),(0x3a5b04,0x3a5b08),(0x3a5b42,0x3a5b43),
                      (a.SHARED,a.SHARED+35),(a.START,0x5358e5),(0x536000,0x536074),
                      (0x536200,0x5363c0)):
            restored[lo:hi]=self.base[lo:hi]
        self.assertEqual(a.rumors.a.inventory_heading.checksum(restored),self.base)

    @unittest.skipUnless((a.ROOT/"evidence/results.json").exists(),"Requires private forest recordings")
    def test_recorded_runs(self):
        folder=a.ROOT/"evidence"
        result=a.verify(folder,self.base,self.trial)
        self.assertEqual(result,json.loads((folder/"results.json").read_text()))
        self.assertEqual(a.gallery(folder,result),(folder/"index.html").read_text())
        field=result["campaign"]
        self.assertEqual(field["rows"],49130)
        self.assertEqual(field["army"],19700)
        self.assertEqual(field["pixels"],[1279,1298,1188,1272])
        self.assertEqual(field["after"]["waits"],[[22847,22850],[22873,22876],[22893,22896],[22920,22925]])
        self.assertEqual(result["slow"]["pixels"],field["pixels"])
        self.assertEqual(result["routes"],dict(julian=9,ellen=44,sarah=46,monika=41,thomas=49))
        self.assertEqual(result["probes"],dict(slots=3072,bits=1427,samples=229379))
        with self.assertRaisesRegex(ValueError,"Wrong campaign image"):
            a.verify_pair(folder,candidate=a.PARENT)
