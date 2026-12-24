"""Equipment headings use the menu atlas and leave the original stat table intact."""
import struct
import unittest

from tools import gear_labels as gear, item_stats, regression as r, shop_prompts as shop


class GearLabels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base=bytearray(r.rom_bytes())
        reader=shop.assemble()
        base[shop.CODE:shop.CODE+len(reader)]=reader
        for pos,data in item_stats.edits(base):
            base[pos:pos+len(data)]=data
        cls.base=bytes(base)
        cls.image=gear.apply(cls.base)

    def test_calls_and_pointers(self):
        self.assertEqual(self.image[gear.CODE:gear.CODE+16],
                         bytes.fromhex("08 DA A2 C0 19 4C 6C F9 08 DA A2 8C 1A 4C 6C F9"))
        self.assertEqual([pos for pos,_ in gear.edits(self.base)],
                         [gear.GUARD,gear.CODE,gear.HOOK,gear.STATS,gear.TABLE,gear.ACTION])
        self.assertEqual(self.image[0x3DF830:0x3DFA80],self.base[0x3DF830:0x3DFA80])
        self.assertEqual(self.image[0x16A700:0x16AD20],self.base[0x16A700:0x16AD20])
        original=struct.unpack_from("<24H",self.base,0x16A700)
        current=struct.unpack_from("<24H",self.image,gear.ACTION)
        self.assertEqual([i for i,(a,b) in enumerate(zip(original,current)) if a!=b],[2,3,4])
        addresses=struct.unpack_from("<38H",self.image,gear.TABLE)
        self.assertEqual([i for i,a in enumerate(addresses) if a],[33,34,35,36])
        self.assertEqual(struct.unpack_from("<H",self.image,0xffde)[0],sum(self.image)&65535)

    def test_seven_cells_and_padding(self):
        areas=[]
        for first,text,_ in gear.LABELS:
            pts=gear.lettering(text)
            self.assertLess(max(x for x,y in pts),32)
            areas.append((first,2,pts))
        payload=gear.expected_buffer(bytes([0,0xaa])*32*38,areas)
        self.assertEqual(payload[1::2],bytes([0xaa])*32*38)
        self.assertEqual(payload[33*64:37*64:2],gear.pack()[76:])

    def test_reject_overlap_and_shared_refs(self):
        for pos in (gear.GUARD,gear.CODE,gear.HOOK,gear.STATS,gear.TABLE,gear.ACTION,0x3DF939,shop.CODE):
            bad=bytearray(self.base)
            bad[pos]^=1
            with self.subTest(offset=pos),self.assertRaises(ValueError):
                gear.edits(bad)
        alias=bytearray(self.base)
        alias[0x3DF943]=0x31
        with self.assertRaisesRegex(ValueError,"shared"):
            gear.edits(alias)
