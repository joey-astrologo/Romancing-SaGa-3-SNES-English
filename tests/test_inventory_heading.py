"""Inventory nameplate alternatives and the combined English menu trial."""
import unittest
from tools import inventory_heading as h


class Heading(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path=h.r.WORK/"elm-tests/trial.sfc"
        if path.exists():
            cls.elm=path.read_bytes()
        else:
            from tools import elm_preview
            cls.elm=elm_preview.builds()[-1]
        cls.parent=h.items.direct(cls.elm)

    def test_compressed_header_list(self):
        original=h.label_refs(self.parent)
        for label in h.CHOICES:
            cart=h.build(self.parent,label)
            starts=h.label_refs(cart)
            for index,old in enumerate(original):
                if index==3:
                    extra=bytes((0x3a,)) if label=="Inventory" else b""
                    self.assertEqual(starts[index],old+extra)
                elif index==9:
                    self.assertEqual(starts[index],old.replace(b"\x26",b"\x33"))
                else:
                    self.assertEqual(starts[index],old)
            self.assertEqual(cart[0x3df859:0x3df85b],cart[0x3df870:0x3df872])
            self.assertEqual(cart[0x5f5a6],4 if label=="Inventory" else 3)

    def test_writes_stay_guarded(self):
        for address in (h.BANK,h.UPLOAD,h.SOURCE+9,0x3df870):
            cart=bytearray(self.parent)
            cart[address]^=1
            with self.assertRaises(ValueError):
                h.build(cart,"Inventory")
        with self.assertRaises(ValueError):
            h.build(self.parent,"Bag")

    def test_layout_and_bitplanes(self):
        for label in h.CHOICES:
            rom=h.build(self.parent,label)
            ink=h.items.bold(label,h.OFFSET[label])
            self.assertEqual((min(x for x,y in ink),max(x for x,y in ink)),
                             (16,65) if label=="Inventory" else (25,53))
            self.assertEqual(rom[h.BANK+257:h.BANK+576:2],bytes(160))
            self.assertEqual(rom[h.BANK+256:h.BANK+576:2],
                             h.items.shop_prompts.cell_data(label,5,h.OFFSET[label]-16))

    def test_menu_edits_do_not_overlap_arrival(self):
        for label in h.CHOICES:
            joined=h.combine(self.elm,label)
            self.assertEqual(h.r.sha(joined),h.JOINED[label])
            self.assertEqual(joined[0x530000:0x550000],h.tavern_84c.build_pager(self.elm)[0x530000:0x550000])
            total=sum(joined)&65535
            expected=(total^65535).to_bytes(2,"little")+total.to_bytes(2,"little")
            for p in (0xffdc,0x40ffdc):
                self.assertEqual(joined[p:p+4],expected)

    @unittest.skipUnless((h.ROOT/"join/results.json").exists(),"Local menu trials required")
    def test_private_evidence(self):
        self.assertEqual(h.check_shop(h.ROOT/"join/shop"),{"buy":7,"sell":6,"poor":3})
        for result in h.verify(h.ROOT,self.elm):
            self.assertEqual((result["screens"],result["headings"]),(60,56))
        for result in h.verify_joined(h.ROOT/"join",self.elm).values():
            self.assertEqual((result["exit"],result["return_wram"],result["empty"]),(2001,25,440))
            self.assertEqual(sum(v["inventory"]["grants"] for v in result["camp"].values()),22)
