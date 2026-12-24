"""Check the weapon-specific panel edits and battle replay guards."""
import struct
import unittest

from tools import battle_weapons as weapons, inventory_check as inv


class BattleWeapons(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = weapons.r.rom_bytes()

    def test_caller_and_storage_guards(self):
        for pos,message in ((weapons.WIDTH,"width call"),(weapons.DRAW,"draw call"),
                            (0x3D0A78,"weapon record"),(0x17E5EB,"panel layout"),
                            (weapons.CODE,"occupied"),(0x3FE59F,"occupied")):
            with self.subTest(offset=pos):
                image = bytearray(self.rom)
                image[pos] ^= 1
                with self.assertRaisesRegex(ValueError,message):
                    weapons.edits(image)

    def test_edits_and_checksum(self):
        edits = weapons.edits(self.rom)
        self.assertEqual([(pos,len(data)) for pos,data in edits],
                         [(0x2384B,4),(0x2380F,4),(0x3FE100,254),
                          (0x3FE200,352),(0x3FE360,288),(0x3FE480,288)])
        trial = weapons.apply(self.rom)
        digest = sum(trial)&65535
        self.assertEqual(struct.unpack_from("<HH",trial,0xFFDC),(65535^digest,digest))
        for pos,data in edits:
            self.assertEqual(trial[pos:pos+len(data)],data)
        for _,slot,_,_ in weapons.NAMES:
            pos = inv.address(slot)
            self.assertEqual(trial[pos:pos+8],self.rom[pos:pos+8])

    def test_panel_maximum_and_trace(self):
        orig = weapons.expected_trace(False)
        trial = weapons.expected_trace(True)
        self.assertEqual(len(trial),24)
        self.assertEqual([b for a,b in zip(orig,trial) if a!=b],[
            "10561 C2384F FD02C0 0 4","10562 C2380F FD02C0 0 4",
            "10562 C23813 FD02C0 0 4","10562 C2380F FD2856 1 4",
            "10563 C23813 FD2856 1 4","10651 C2384F FD0370 0 4"])
        for (_,slot,_,_),(_,_,rows) in zip(weapons.NAMES,weapons.ROWS):
            self.assertEqual(rows[0][0],inv.address(slot)+0xC00000)

    def test_pattern_pixels_and_edge(self):
        for (_,_,cells,name),count in zip(weapons.NAMES,(226,276,243)):
            data = weapons.pattern(name,cells)
            ink = set()
            for start in (0,len(data)//2):
                self.assertEqual(data[start:start+16],bytes.fromhex("fc 85 fc 86")*4)
                for i in range(2*cells):
                    for j in range(8):
                        p = start+16*(i+1)+2*j
                        bits = data[p] & ~data[p+1]
                        for k in range(8):
                            if bits & (128>>k):
                                ink.add((8*i+k,j+(8 if start else 0)))
            self.assertEqual(len(ink),count)
            self.assertEqual(ink,set(weapons.latin.compose(name,weapons.batch.FONT)[0]))
        with self.assertRaisesRegex(ValueError,"does not fit"):
            weapons.pattern("Longsword Longsword",4)

    def test_staging_protects_adjacent_tiles(self):
        data = weapons.pattern("Longsword",4)
        before = bytes([171])*1024
        after = bytearray(before)
        after[0x30:0xc0] = data[:144]
        after[0x230:0x2c0] = data[144:]
        weapons.verify_staging(before,after,data)
        for index in (0x2f,0x30,0xc0,0x22f,0x2c0):
            after[index] ^= 1
            with self.assertRaisesRegex(ValueError,"WRAM"):
                weapons.verify_staging(before,after,data)
            after[index] ^= 1
