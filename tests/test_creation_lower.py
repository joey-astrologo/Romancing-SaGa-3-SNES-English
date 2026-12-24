"""Second transfer, cell reuse and the Ridge character profile call."""
import struct
import unittest

from tools import creation_lower as lower, creation_stats as stats, direct_panel, regression as r, status_panel


class CreationLower(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        image=bytearray(r.rom_bytes())
        for module in (status_panel,direct_panel,stats):
            for pos,data in module.edits(image):
                image[pos:pos+len(data)]=data
        cls.parent=bytes(image)
        cls.trial=lower.apply(cls.parent)

    def test_only_profile_changes(self):
        chunks=dict(lower.edits(self.parent))
        self.assertEqual(list(chunks),[0x23FA37,0x23FB40,0x23FC00,0x23FC80,0x23FD00])
        self.assertEqual(len(chunks[stats.CODE]),114)
        self.assertEqual(lower.REPLACEMENTS,{stats.CODE:r.sha(self.parent[stats.CODE:stats.CODE+114])})
        self.assertEqual(chunks[stats.CODE][46:49],bytes.fromhex("20 40 FB"))
        self.assertEqual(chunks[lower.TIMING],struct.pack("<8H",5,5,5,5,5,5,8,7))
        self.assertEqual(struct.unpack_from("<H",self.trial,0xffde)[0],sum(self.trial)&65535)

    def test_compact_tiles(self):
        layout,graphics=lower.pack(self.parent)
        self.assertEqual(layout[:31],self.parent[stats.LAYOUT:stats.LAYOUT+31])
        self.assertEqual(layout[-1],255)
        self.assertEqual(len(graphics),22*32)
        cursor,addresses=31,[]
        for x,y,n,label in status_panel.FIELDS[3:]:
            self.assertEqual(layout[cursor:cursor+3],bytes((x,y,n)))
            ids=struct.unpack_from(f"<{n}H",layout,cursor+3)
            addresses.extend(ids)
            row=b"".join(graphics[(tile-0x380)*8:(tile-0x380)*8+32] for tile in ids)
            self.assertEqual(row,status_panel.tiles(label,n)[::2])
            cursor+=3+2*n
        self.assertEqual(len(addresses),27)
        self.assertEqual(set(addresses),set(range(0x380,0x3D8,4)))
        self.assertEqual(addresses.count(addresses[2]),6)
        self.assertEqual(0x1C00+len(graphics),0x1EC0)
        self.assertLess(0x1EC0,0x1EF0)
        self.assertLess(0x372C+2*len(graphics),0x3D00)

    def test_collisions_and_dependencies(self):
        for pos in (*dict(lower.edits(self.parent)),stats.CALL,stats.STUB,0x5F4BA,
                    status_panel.DATA,status_panel.LAYOUT):
            image=bytearray(self.parent)
            image[pos]^=1
            with self.subTest(pos=pos),self.assertRaises(ValueError):
                lower.edits(image)
