from contextlib import closing
import sqlite3
import string
import unittest

from tools import batch, cartridge, ending_check, font, latin, regression as r, sfc


class Batch(unittest.TestCase):
    def test_font_prefix_is_the_playable_alphabet(self):
        image = ending_check.cartridges()[2][0]
        self.assertEqual(len(batch.PILOT_FONT),44)
        self.assertEqual(tuple(batch.FONT)[:44],tuple(batch.PILOT_FONT))
        for pos,data in ((cartridge.FINAL_WIDTHS,batch.WIDTHS[:44]),(cartridge.TRIAL_MASKS,batch.MASKS[:44*64])):
            self.assertEqual(image[pos:pos+len(data)],data)

    def test_dialogue_glyphs_and_spacing(self):
        self.assertEqual(len(batch.FONT),86)
        self.assertLessEqual(len(batch.FONT),cartridge.FONT_SLOTS)
        self.assertTrue(set(string.ascii_letters+string.digits)<=batch.FONT.keys())
        self.assertEqual({batch.width(c)-1 for c in string.digits},{7})
        shapes = set()
        for char in batch.FONT:
            ink,advance = latin.letter(char,batch.FONT)
            self.assertEqual(bool(ink),char!=" ")
            self.assertTrue(all(0<=x<advance-1 and 1<=y<=14 for x,y in ink),char)
            self.assertNotIn(frozenset(ink),shapes,char)
            shapes.add(frozenset(ink))
            # Advances of 3 and 4 cover all 16 starting phases.
            for phase in range(16):
                narrow = (-phase)%4
                spaces = ((phase-3*narrow)%16)//4
                row = "i"*narrow+" "*spaces+char+"!"
                self.assertEqual((batch.width(row[:-2])-1)%16,phase)
                data = bytes.fromhex(batch.pack(row,9)["encoded"])
                pixels,blocks = batch.decode(data)
                self.assertEqual(pixels,latin.compose(row,batch.FONT)[0])
                font.tiles(pixels,blocks)

    def test_readback_including_split_letters(self):
        row = "Julian, as friends."
        data = bytes.fromhex(batch.pack(row,9)["encoded"])
        self.assertTrue(any(0x50<c<0x60 for c in data))
        self.assertEqual(batch.decode(data)[0],latin.compose(row,batch.FONT)[0])
        with self.assertRaises(ValueError):
            batch.decode(data[1:])

    def test_pages_and_bounds(self):
        words = sfc.symbols(["I mean,","*newline","sure.","*pause","*newline","maybe","*pause"])
        pages = batch.layout(words,9,3)["pages"]
        self.assertEqual([[row["text"] for row in page] for page in pages],[["I mean,","sure."],["maybe"]])
        self.assertEqual(batch.layout(words,9,1)["issue"],"too many rows")
        self.assertEqual(batch.layout(list("W"*20),9,3)["issue"],"long word")
        self.assertEqual(batch.layout([],9,3)["issue"],"empty text")

    def test_hold_uncertain_blocks(self):
        result = batch.assess("choice",["*NPCname $01"],["@","*pause"])
        self.assertEqual(result["issues"],["choice","live name or directive","pause count","missing glyphs"])
        self.assertEqual(result["missing"],["@"])
        self.assertFalse(result["trials"])

    def test_local_sample(self):
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            report = batch.scan(db,r.rom_bytes())
        stats = report["stats"]
        self.assertEqual((stats["passages"],stats["events"],stats["measured"]),(547,182,437))
        self.assertEqual(stats["missing"],{})
        self.assertEqual(stats["fits"],{"9x3":381,"14x4":420})
        self.assertEqual(stats["outside_pilot"],{"9x3":375,"14x4":413})
        self.assertEqual(stats["issues"],{"choice":74,"pause count":29,"live name or directive":7})
