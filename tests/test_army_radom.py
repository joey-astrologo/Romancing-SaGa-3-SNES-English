"""Preserve the mass battle and transfer only the dialogue following victory."""
import unittest
from tools import army_radom as a


class ArmyRadom(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source=a.r.WORK/"elm-tests/trial.sfc"
        if source.exists():
            elm=source.read_bytes()
        else:
            from tools import elm_preview
            elm=elm_preview.builds()[-1]
        cls.base=a.orders.build(a.inventory_heading.combine(elm,"Inventory"))
        cls.info=a.compile_event()
        cls.image=a.build(cls.base)

    def test_verbatim_and_omitted_reference(self):
        pages=a.layout()
        self.assertEqual([len(p) for p in pages.values()],[1,2,1])
        self.assertEqual(" ".join(pages[61940][0]),
                         "Normally, my father-in-law should be standing at your side, "
                         "but Godwin's betrayal has surely earned him the death penalty.")
        self.assertEqual(self.base[0x3c3110:0x3c3112],b"\x4a\x05")
        self.assertEqual(self.base[0x3c3136:0x3c3138],b"\x4a\x30")
        p=self.info["name_end"]
        self.assertEqual(self.image[p-2:p],b"\x4a\x30")
        self.assertEqual(self.info["data"].count(b"\x4a"),1)
        self.assertEqual(self.info["waits"],[0x5328b7,0x53295e,0x5329bf,0x532a66])

    def test_live_blocks(self):
        text=a.layout()[61940][0][2]
        masks=a.name_window.default_masks(text,a.batch.FONT,(a.batch.width(text)+15)//16)
        self.assertEqual(self.info["masks"],masks[:320])
        self.assertEqual(self.image[0x532e00:0x532f40],masks[:320])
        self.assertEqual(self.image[0x542180:0x542184],bytes.fromhex("5c002c53"))
        self.assertEqual(self.image[0x54212a:0x542130],bytes.fromhex("e2205c905bfa"))

    def test_stock_war_entry(self):
        self.assertEqual(a.r.sha(self.image),a.SHA)
        self.assertEqual(self.base[a.SLOT:a.SLOT+5],bytes(5))
        self.assertEqual(self.image[a.SLOT:a.SLOT+5],bytes(5))
        self.assertEqual(self.base[a.A:0x3c3106],self.image[a.A:0x3c3106])
        self.assertEqual(self.image[0x3c3106:0x3c3108],bytes.fromhex("4f5c"))
        self.assertEqual(self.image[0x532800:0x532803],bytes.fromhex("4b0128"))
        self.assertEqual(self.image[0x532a67:0x532a6c],self.base[0x3c31d3:a.B])
        self.assertEqual(self.image[0x542200:0x542247],self.base[0x542200:0x542247])
        self.assertEqual(self.image[0x542247:0x54224b],bytes.fromhex("5c002d53"))
        self.assertEqual(self.image[0x532d3d:0x532d41],bytes.fromhex("5c8c1cc0"))

    def test_restore_and_masks(self):
        copy=bytearray(self.image)
        self.assertEqual(len(self.info["bits"]),125)
        for pc in self.info["bits"]:
            i,bit=divmod(pc-0x530000,8)
            self.assertTrue(copy[0x540000+i]&(1<<bit))
            copy[0x540000+i]^=1<<bit
        for p,q in ((0x3c3106,0x3c3108),(0x532800,0x532a6c),(0x532c00,0x532d41),
                    (0x532e00,0x532f40),(0x542112,0x542113),(0x542180,0x542184),(0x542247,0x54224b)):
            copy[p:q]=self.base[p:q]
        self.assertEqual(a.inventory_heading.checksum(copy),self.base)
        with self.assertRaises(ValueError):
            a.build(self.image)

    @unittest.skipUnless((a.ROOT/"evidence/results.json").exists(),"Private campaign recordings required")
    def test_original_map(self):
        report=a.verify(a.ROOT/"evidence",self.base,self.image)
        self.assertEqual(report["guard"],272)
        self.assertEqual(report["samples"],229379)
        self.assertEqual(report["markers"],1270)
        self.assertEqual(report["field"]["battle_frames"],7099)
        self.assertEqual(report["field"]["idle"],38448)
        self.assertEqual(report["field"]["pixels"],[2958,5308,5799,5888])
        with self.assertRaises(ValueError):
            a.verify_pair(a.ROOT/"evidence",candidate=a.BASE)
