"""Maple high-resolution names, common glyph sources and keyboard call sites."""
import struct
import unittest

from tools import batch, cartridge, creation_cedar, creation_grove, creation_maple as maple
from tools import creation_profile, creation_vale, latin, name_entry, party_names
from tools import player_names, regression as r, status_panel


class CreationMaple(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        native=r.rom_bytes()
        base=bytearray(native)
        for pos,data in (*player_names.keyboard_edits(native),*status_panel.pack(status_panel.titles(native)),
                         (cartridge.TRIAL_MASKS,batch.MASKS),(cartridge.FINAL_WIDTHS,batch.WIDTHS)):
            base[pos:pos+len(data)]=data
        profile=creation_profile.apply(party_names.apply(bytes(base)))
        cls.parent=creation_cedar.apply(creation_grove.apply(creation_vale.apply(profile)))
        cls.trial=maple.apply(cls.parent)

    def test_unchanged_stock_path_and_profile_span(self):
        edits=dict(maple.edits(self.parent))
        self.assertEqual(list(edits),[0x52950,0x58B8C,0x58DD8,0x58DE0,0x58EEF,0x58F70,0x5906A,
                                      0x598DA,0x2F3280,0x399E49])
        self.assertEqual(maple.REPLACEMENTS,{maple.PROFILE:r.sha(self.parent[0x52950:0x52993])})
        self.assertEqual(len(edits[maple.PROFILE]),67)
        self.assertEqual(self.trial[0x52950:0x52963],self.parent[0x52950:0x52963])
        self.assertEqual(self.trial[0x52963:0x52969],bytes.fromhex("22 f0 33 ef 28 60"))
        self.assertEqual(0x5297B+struct.unpack_from("b",self.trial,0x5297A)[0],0x52963)
        self.assertEqual(self.trial[0x52980:0x52993],self.parent[0x52980:0x52993])
        self.assertEqual(self.trial[0x58E2E:0x58ED8],self.parent[0x58E2E:0x58ED8])
        self.assertEqual(self.trial[0x3D1480:0x3D14C0],self.parent[0x3D1480:0x3D14C0])
        self.assertEqual(self.trial[0x69A00:0x6A200],self.parent[0x69A00:0x6A200])
        self.assertEqual(struct.unpack_from("<H",self.trial,0xffde)[0],sum(self.trial)&65535)

    def test_keyboard_targets_and_live_bounds(self):
        edits=dict(maple.edits(self.parent))
        self.assertEqual(self.trial[0x58B8C:0x58B8E],bytes.fromhex("fa 03"))
        self.assertEqual(self.trial[0x58EEF:0x58EF1],bytes.fromhex("fa 03"))
        for start,end in ((0x58DD8,0x58DF4),(0x58F70,0x58F8C),(0x598DA,0x59902)):
            self.assertEqual(start+6+edits[start][5],end)
        self.assertEqual(0x598DA+len(edits[0x598DA])+edits[0x598DA][-1],0x59902)
        self.assertEqual(self.trial[0x58DE0:0x58DE7],bytes.fromhex("22 50 9e f9 4c 2e 99"))
        self.assertLessEqual(maple.CODE+len(edits[maple.CODE]),0x2F3480)
        self.assertLessEqual(maple.LIVE+len(edits[maple.LIVE]),0x39A000)
        self.assertEqual(self.trial[0x2F33F0:0x2F33F4],bytes.fromhex("22 80 32 ef"))
        self.assertEqual(self.trial[0x598DA:0x598DF],bytes.fromhex("22 49 9e f9 b0"))
        self.assertEqual(self.trial[0x5906A:0x5906D],bytes.fromhex("20 e0 8d"))
        self.assertIn(bytes.fromhex("22 a0 33 ef a9 00 7c"),edits[maple.LIVE])
        self.assertIn(bytes.fromhex("c9 08 00 b0"),edits[maple.LIVE])

    def test_mask_shifts_at_every_boundary(self):
        # Reconstruct the two affected 8-pixel tiles directly from the
        # ROM words and compare with Bold's original foreground points.
        for char in name_entry.UPPER+name_entry.LOWER:
            glyph=self.trial[0x52D00+name_entry.CODES[char]]
            points,width=latin.letter(char,batch.FONT)
            self.assertEqual(width,self.trial[cartridge.FINAL_WIDTHS+glyph])
            self.assertLessEqual(width,9)
            for pen in range(16):
                found=set()
                for row in range(16):
                    mask=struct.unpack_from("<H",self.trial,cartridge.TRIAL_MASKS+64*glyph+4*row+2)[0]
                    shifted=(mask<<1)>>(pen%8)
                    found.update((pen//8*8+col,row) for col in range(16)if shifted&(0x8000>>col))
                self.assertEqual(found,{(x+pen,y)for x,y in points})

    def test_cursor_merge_covers_widest_input(self):
        # The blue preview is merged backward through the first five 16px cells.
        render=dict(maple.edits(self.parent))[maple.CODE]
        start=render.index(bytes.fromhex("e2 20 bd 29 2b 1d 28 2b 9d 28 2b ca ca 10"))
        self.assertEqual(render[start-3],0xa2)
        merged=struct.unpack_from("<H",render,start-2)[0]+2
        self.assertEqual(merged,5*64)
        self.assertEqual(batch.width("WWWWWWWW")-1,72)
        for char in name_entry.UPPER+name_entry.LOWER:
            self.assertLessEqual(batch.width("W"*7+char)-1,merged//64*16)

    def test_source_guard_failures(self):
        for pos in (*dict(maple.edits(self.parent)),0x52992,0x58B87,0x58ED3,creation_cedar.CODE,
                    0x2D9C06,name_entry.DATA,0x52D00+name_entry.CODES["A"],
                    cartridge.FINAL_WIDTHS,cartridge.TRIAL_MASKS):
            damaged=bytearray(self.parent)
            damaged[pos]^=1
            with self.subTest(offset=pos),self.assertRaises(ValueError):
                maple.edits(damaged)
