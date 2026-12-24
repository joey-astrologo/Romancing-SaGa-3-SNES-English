"""Verify exact Steam wording, original combat, speaker and live-name dispatch."""
import json
import unittest

from tools import larch_palace as p


class LarchPalace(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=p.SOURCE.read_bytes() if p.SOURCE.exists() else p.larch.combined(p.a.SOURCE.read_bytes())
        cls.trial=p.build(cls.parent)
        cls.info=p.compile_event()

    def test_matching_caller_and_each_pause(self):
        rom=p.source()
        space=p.a.sfc.search_space(rom)
        matches=[]
        for lo,hi in p.SPANS.values():
            pos=lo
            for piece in rom[lo:hi].split(b"\x2c")[:-1]:
                self.assertEqual(list(p.a.sfc.occurrences(piece,space)),[pos])
                pos+=len(piece)
                matches.append(0xc00000+pos)
                pos+=1
            self.assertEqual(pos,hi)
        self.assertEqual(tuple(matches),p.ORIGINAL)
        self.assertEqual([len(v) for v in p.PAGES.values()],[4,3,2])
        self.assertEqual(" ".join(p.PAGES[62248][0]),
                         "I understand now. Godwin was dancing to your tune. What do you want? Who sent you?")
        self.assertEqual(" ".join(p.PAGES[62273][1]),
                         "The chair surprisingly contours to my fiendish bottom. If you want it, come and take it, puny humans.")

    def test_names_and_native_controls(self):
        self.assertEqual(list(self.info["names"]),[0x536865,0x536899,0x536919,0x5369f8])
        self.assertEqual(self.parent[0x3c348a:0x3c348c],b"\x4a\xfd")
        for pc,token in zip(self.info["names"],("3b08","4a30","4a30","3b08")):
            self.assertEqual(self.trial[pc-2:pc],bytes.fromhex(token))
        self.assertEqual(len(self.info["waits"]),9)
        self.assertEqual([self.trial[pause] for pause in self.info["waits"]],[0x2c]*9)
        self.assertNotEqual(self.trial[self.info["waits"][1]+1],0x24)
        for pc,at in self.info["moved"].items():
            self.assertEqual(self.trial[at],self.parent[pc-0xc00000],hex(pc))
        self.assertEqual(self.trial[0x536b64:0x536b93],self.parent[0x3c3559:0x3c3588])

    def test_only_throne_overlay(self):
        self.assertEqual(p.r.sha(self.trial),p.SHA)
        with self.assertRaisesRegex(ValueError,"Expected Larch FULL"):
            p.build(self.trial)
        self.assertEqual(p.a.event_direct.SLOT.unpack_from(self.trial,p.SLOT),(0x6800,0x53,0x6b93))
        self.assertEqual(len(self.info["bits"]),163)
        restored=bytearray(self.trial)
        for pc in self.info["bits"]:
            byte,bit=divmod(pc-0x530000,8)
            self.assertTrue(0xd00<=byte<0xe00 and restored[0x540000+byte]&(1<<bit))
            restored[0x540000+byte]^=1<<bit
        for lo,hi in ((p.SLOT,p.SLOT+5),(0x534627,0x53462b),(p.START,0x536b93),
                      (0x537000,0x537083),(0x537100,0x537130),(0x537200,0x537680)):
            restored[lo:hi]=self.parent[lo:hi]
        self.assertEqual(p.a.army.prev.inventory_heading.checksum(restored),self.parent)

    @unittest.skipUnless((p.ROOT/"evidence/results.json").exists(),"Requires private throne captures")
    def test_recorded_campaign(self):
        root=p.ROOT/"evidence"
        result=p.verify(root,self.parent,self.trial)
        self.assertEqual(result,json.loads((root/"results.json").read_text()))
        self.assertEqual(p.gallery(root,result),(root/"index.html").read_text())
        self.assertEqual((result["slots"],result["markers"],result["samples"]),(3072,1610,229379))
        campaign=result["campaign"]
        self.assertEqual(campaign["pixels"],[863,980,1506,1284,3314,3606,3698,4715,5369])
        self.assertEqual(campaign["boss"],6168)
        self.assertEqual(len(campaign["differing_7e"]),18)
        self.assertEqual(campaign["trial"]["live"],[66471,66601,66936,67284])
        self.assertEqual([hi for _,hi in campaign["trial"]["waits"]],list(p.TAPS))
        self.assertEqual([hi for _,hi in campaign["control"]["waits"]],[p.TAPS[0],*p.TAPS[2:]])
        with self.assertRaisesRegex(ValueError,"Wrong throne replay"):
            p.verify_pair(root,candidate=p.PARENT)
