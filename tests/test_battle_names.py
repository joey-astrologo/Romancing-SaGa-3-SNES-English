"""Battle name allocation, encoding and pixel boundaries without booting a core."""
import struct
import unittest

from tools import battle_names as trial, batch, cartridge, latin, name_entry, regression as r


class BattleNames(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom=r.rom_bytes()
        base=bytearray(rom)
        base[0x3CE59A:0x3CE59F]=bytes.fromhex("4A 02 50 9C 24")
        for pos,payload in ((cartridge.FINAL_WIDTHS,batch.WIDTHS),(cartridge.TRIAL_MASKS,batch.MASKS)):
            base[pos:pos+len(payload)]=payload
        cls.base=name_entry.apply(rom,base)

    def test_patch_and_storage(self):
        image=trial.apply(self.base)
        self.assertEqual(len(image),len(self.base))
        self.assertEqual(image[0x237A5:0x237A9],bytes.fromhex("22 00 F8 FF"))
        self.assertEqual(image[0x237CB:0x237CF],bytes.fromhex("22 00 F9 FF"))
        self.assertEqual(image[0x3D1480:0x3D14C0],self.base[0x3D1480:0x3D14C0])
        inverse,total=struct.unpack_from("<HH",image,0xFFDC)
        self.assertEqual(total,sum(image)&65535)
        self.assertEqual(inverse,total^65535)
        for offset,error in ((0x3FF800,"Occupied"),(0x237CB,"Changed"),(0x52DE6,"keyboard"),
                             (cartridge.TRIAL_MASKS,"Bold")):
            bad=bytearray(self.base)
            bad[offset]^=1
            with self.assertRaisesRegex(ValueError,error):
                trial.apply(bad)

    def test_all_letter_bounds_and_padding(self):
        self.assertEqual(batch.MASKS[:64],bytes(64))
        for char in name_entry.UPPER+name_entry.LOWER:
            self.assertLessEqual(latin.letter(char,batch.FONT)[1],9)
            for count in range(1,9):
                text=char.upper()+char*(count-1)
                _,_,width,cells=trial.layout(text)
                self.assertLessEqual(width,cells*16)
                self.assertTrue(3<=cells<=5)
        for text in ("","a","X a","A"*9,"X:"):
            with self.assertRaisesRegex(ValueError,"Invalid"):
                trial.layout(text)

    def test_outline_at_third_tile_and_preserved_edges(self):
        before=bytes([0,0x55,0,0xAA])*256
        for name,width,cells in (("W"*8,73,5),("A"*8,65,5),("I"*8,41,3),("Abcdefgh",50,4)):
            result=trial.staged(before,name)
            self.assertEqual(trial.layout(name)[2:],(width,cells))
            for start in (0,512):
                end=start+64+32*cells
                self.assertEqual(result[start:start+64],before[start:start+64])
                self.assertEqual(result[end:start+512],before[end:start+512])
            if name=="W"*8:
                edge=[result[64+144+(i//8)*512+(i%8)*2] for i in range(16)]
                self.assertEqual(edge.count(128),9)
                self.assertLessEqual(set(edge),{0,128})
