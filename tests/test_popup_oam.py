"""Sprite geometry, palette, priority and timing in the Rev 1 battle replay."""
import struct
import unittest

from tools import battle, popup_oam as popup, regression as r


class PopupOam(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = r.rom_bytes()

    def sample(self):
        # Stun's first frame. The last two sprites share an origin.
        data = bytearray(5152)
        data[68:80] = bytes.fromhex("92 8E 66 3A 92 8D 68 3A 92 8D 6A 3A")
        struct.pack_into("<7H",data,962,0x7fff,0x77bd,0x6f7b,0x6739,0x5ef7,0x56b5,0)
        data[1056:3104] = self.rom[0x26F200:0x26FA00]
        for index in range(15):
            pos,address = battle.locations(index)
            dest = 1056+address-0x8000
            data[dest:dest+32] = battle.expand(self.rom[pos:pos+26])
        return data

    def test_high_table_and_ninth_tile_bit(self):
        raw = bytearray(544)
        raw[508:512] = bytes([251,5,0x80,1])
        raw[-1] = 0xC0
        self.assertEqual(list(popup.objects(raw))[-1],(127,-5,5,0x180,1,1))
        self.assertEqual(list(popup.objects(raw))[-2],(126,0,0,0,0,0))
        with self.assertRaises(ValueError):
            list(popup.objects(raw[:-1]))

    def test_front_sprite_wins_overlap(self):
        rows,ink = popup.frame_data(self.sample(),11051,self.rom)
        self.assertEqual([row[0] for row in rows],[17,18,19])
        self.assertEqual(ink[156,143],(255,)*3)
        self.assertTrue(all(154<=x<162 and 141<=y<150 for x,y in ink))

    def test_palette_and_geometry_failures(self):
        for changed in (68,70,71,516,962,1056+32*0x66,1056+32*0x76,1056+32*0x77):
            data = self.sample()
            data[changed] ^= 4
            with self.subTest(changed=changed),self.assertRaises(ValueError):
                popup.frame_data(data,11051,self.rom)

    def test_exact_entry_exit_and_shared_tile(self):
        self.assertEqual(popup.expected("miss",30),
                         [(17,220,160,0x64,0x3A,0),(18,228,160,0x66,0x3A,0)])
        self.assertEqual(popup.expected("stun",30)[0],(17,152,144,0x66,0x3A,0))
        for frame in (11050,11082,12728,12760):
            self.assertEqual(popup.frame_data(bytes(5152),frame,self.rom),([],{}))
            with self.assertRaises(ValueError):
                popup.frame_data(self.sample(),frame,self.rom)
        for frame in (11051,11081,12729,12759):
            with self.assertRaises(ValueError):
                popup.frame_data(bytes(5152),frame,self.rom)
