"""Confirmation-only draw, graphics bounds and title reader dependencies."""
import struct
import unittest

from tools import creation_stats as stats, direct_panel, regression as r, status_panel


class CreationStats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        image=bytearray(r.rom_bytes())
        for module in (status_panel,direct_panel):
            for pos,data in module.edits(image):
                image[pos:pos+len(data)]=data
        cls.parent=bytes(image)
        cls.image=stats.apply(cls.parent)

    def test_one_local_call(self):
        chunks=dict(stats.edits(self.parent))
        self.assertEqual(list(chunks),[0x52AF8,0x5971B,0x23FA37,0x23FB00,0x23FB30])
        self.assertEqual(chunks[stats.CALL],bytes.fromhex("20 F8 2A"))
        self.assertEqual(chunks[stats.STUB],bytes.fromhex("22 37 FA E3 60"))
        self.assertEqual(chunks[stats.CODE][:4],bytes.fromhex("22 60 F4 E3"))
        self.assertEqual(chunks[stats.TIMING],struct.pack("<8H",14,14,14,4,9,14,3,2))
        self.assertEqual(self.image[0x5971E:0x23FA37],self.parent[0x5971E:0x23FA37])
        self.assertEqual(struct.unpack_from("<H",self.image,0xffde)[0],sum(self.image)&65535)

    def test_map_and_prompt_boundary(self):
        shape=dict(stats.edits(self.parent))[stats.LAYOUT]
        cursor,cell=0,0
        for x,y,n in ((17,4,4),(24,4,4),(26,2,3)):
            self.assertEqual(shape[cursor:cursor+3],bytes((x,y,n)))
            self.assertEqual(struct.unpack_from(f"<{n}H",shape,cursor+3),
                             tuple(0x228+4*(cell+i) for i in range(n)))
            cell+=n
            cursor+=3+2*n
        self.assertEqual(shape[cursor:],b"\xff")
        self.assertEqual(0x1140+32*cell,0x12A0)
        self.assertLess(0x12A0,0x12C0)
        self.assertEqual(self.image[0x59728:0x5972B],bytes.fromhex("A9 C0 12"))

    def test_reject_collisions_and_dependencies(self):
        for pos in (*dict(stats.edits(self.parent)),status_panel.CODE,status_panel.DATA,
                    status_panel.TABLE,status_panel.LAYOUT,direct_panel.CODE,0x52E7F):
            candidate=bytearray(self.parent)
            candidate[pos]^=1
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                stats.edits(candidate)
