"""Menu default substitutions, high resolution fields and storage boundaries."""
import struct
import unittest

from tools import name_entry, party_names as trial, player_names, regression as r


class PartyNames(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom=r.rom_bytes()
        data=bytearray(rom)
        for pos,payload in player_names.keyboard_edits(rom):
            data[pos:pos+len(payload)]=payload
        cls.base=bytes(data)
        cls.image=trial.apply(cls.base)

    def test_substitutions_and_checksum(self):
        self.assertEqual(trial.NAMES,("Julian","Ellen","Sarah","Thomas","Khalid","Mikhail","Monika","Katarina"))
        edits=trial.edits(self.base)
        self.assertEqual([p for p,_ in edits],[0x529A0,0x52A30,0x5DA27,0x5DABA])
        for idx,name in enumerate(trial.NAMES):
            pos=trial.TABLE+8*idx
            self.assertEqual(self.image[pos:pos+8],name_entry.encode(name.ljust(8)))
            self.assertEqual(trial.defaults(self.base,idx),trial.defaults(self.image,idx))
        for pos,n in ((0x595D4,3),(0x5CE33,3),(0x52950,0x50),(0x529E0,32),
                      (name_entry.GRID,198),(name_entry.DATA,162)):
            self.assertEqual(self.image[pos:pos+n],self.base[pos:pos+n])
        inverse,total=struct.unpack_from("<HH",self.image,0xFFDC)
        self.assertEqual(total,sum(self.image)&65535)
        self.assertEqual(inverse,total^65535)

    def test_guard_rails(self):
        for offset,error in ((0x5DA27,"calls"),(0x5DABA,"calls"),(trial.TABLE+63,"storage"),
                             (trial.CODE,"storage"),(0x52900,"keyboard"),(0x3D14BF,"actor data")):
            image=bytearray(self.base)
            image[offset]^=1
            with self.subTest(offset=offset),self.assertRaisesRegex(ValueError,error):
                trial.edits(image)

    def test_tiles_match_both_halves_of_keyboard_atlas(self):
        pointers,atlas=name_entry.table(2)
        for name in (*trial.NAMES,"W"*8,"Abcdefgh"):
            buf=bytearray()
            for letter in name.ljust(8):
                pos=struct.unpack_from("<H",pointers,2*name_entry.CODES[letter])[0]-0x9A00
                for offset in (0,128):
                    for row in atlas[pos+offset:pos+offset+16]:
                        buf.extend((row,0))
            self.assertEqual(trial.tiles(name),buf)
            self.assertEqual(len(buf),512)
        self.assertEqual(len(trial.ink("Katarina")),448)
        self.assertEqual(max(x for x,y in trial.ink("Katarina")),124)
        self.assertEqual(max(x for x,y in trial.ink("W"*8)),127)
