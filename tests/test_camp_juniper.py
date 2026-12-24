"""Expanded event 858, literal Steam text and controller observations."""
from copy import deepcopy
import unittest
from unittest.mock import patch

from tools import batch, camp_juniper as c, regression as r


class JuniperDialogue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = r.rom_bytes()
        cls.compiled = c.compile_event(cls.rom)

    def test_steam_cells(self):
        source = c.source_pages()
        pages = c.layout()
        self.assertEqual(list(source),list(c.SPEECH))
        self.assertEqual(len(source),13)
        self.assertEqual(sum(map(len,source.values())),25)
        self.assertEqual(source,{k:tuple(" ".join(p) for p in v) for k,v in pages.items()})
        for n,parts in pages.items():
            limit = 208 if n in (61551,61568,61588) else 128
            for rows in parts:
                self.assertTrue(1<=len(rows)<=3)
                self.assertTrue(all(batch.width(s)<=limit for s in rows))
        self.assertTrue(source[61531][0].startswith("Wouldn't've "))
        self.assertIn("Godwin would",source[61588][1])
        self.assertEqual(source[61644][2],"despite no affiliation for our homeland?")
        with patch.object(c,"SOURCE_SHA","wrong"),self.assertRaises(ValueError):
            c.source_pages()

    def test_script(self):
        blob,bits,moved,live = self.compiled
        self.assertEqual((len(blob),len(bits),len(moved),len(live)),(2128,385,107,5))
        self.assertEqual(r.sha(blob),"325a31e1b112f942e23f4261595da4b62d8f1f0da5b4ab93ea6bd5bf50d4babb")
        self.assertEqual([moved[pc] for pc in (c.FIRST,0xFC2D85,0xFC2D8C,0xFC2D8E,
                                              0xFC2DED,0xFC2DEF,c.END)],
                         [c.DEST,0x424679,0x424680,0x424682,0x42484C,0x42484E,0x424850])
        self.assertEqual(blob[0x679:0x687],self.rom[0x3C2D85:0x3C2D93])
        self.assertEqual(blob[-4:],self.rom[0x3C2DED:0x3C2DF1])
        self.assertTrue(all(0x50<=blob[p-c.DEST-1]<=0x5F for p in bits))
        wait = c.verify_literal(self.compiled)
        self.assertEqual(len(wait),24)
        self.assertEqual(sum(blob[p-c.DEST]==0x2C for p in wait),23)
        self.assertEqual(wait[0x424653],"61617b")
        self.assertNotIn("61539",wait.values())

    def test_corruption_guards(self):
        blob,bits,moved,live = self.compiled
        rom = bytearray(self.rom)
        rom[0x3C2D85]^=1
        with self.assertRaises(ValueError):
            c.compile_event(rom)
        for pc in (min(bits),0x424488,0x424551,0x424653-1,0x424689):
            changed = bytearray(blob)
            changed[pc-c.DEST]^=1
            with self.subTest(pc=pc),self.assertRaises(ValueError):
                c.verify_literal((changed,bits,moved,live))
        missing = deepcopy(live)
        missing[0x424689]["masks"]=bytes(256)
        with self.assertRaises(ValueError):
            c.verify_literal((blob,bits,moved,missing))
        with self.assertRaises(ValueError):
            c.verify_literal((blob,bits-{min(bits)},moved,live))
        revised = c.layout()
        revised[61543]=[("Pardon?",)]
        with patch.object(c,"layout",return_value=revised),self.assertRaises(ValueError):
            c.verify_literal(self.compiled)

    def test_callers_and_guard(self):
        blob,_,_,live = self.compiled
        self.assertEqual(list(live),[0x424093,0x4240D4,0x4241BE,0x42448A,0x424689])
        self.assertEqual([blob[p-c.DEST-2:p-c.DEST].hex() for p in live],
                         ["4afc","3b08","4a30","4a30","4a04"])
        self.assertEqual([len(v["masks"]) for v in live.values()],[192,256,320,320,256])
        hook,code,masks = c.edits(blob,live)
        self.assertEqual(hook,(0x3A5B00,bytes.fromhex("5c000245")))
        self.assertEqual((code[0],len(code[1]),masks[0],len(masks[1])),(0x450200,255,0x450400,1344))
        self.assertEqual(r.sha(code[1]),"e4f0977e68c380e4325cfd3fac9d5023ee79106d0d600ccf15f58a4ccfbf1869")
        self.assertEqual(r.sha(masks[1]),"05a4b0f564d6018e89627eed6d8278a37d6bfa352ea843e906dee4c3b102c572")

    def test_natural_route_schedules(self):
        waits = c.verify_literal(self.compiled)
        for hero,count,stop,last in (("mikhail",24,10210,"61669"),("khalid",16,27870,"61617b")):
            extra = c.extra_shots(hero,waits)
            self.assertTrue(set(extra).isdisjoint(c.field.shots(hero)))
            self.assertEqual(max(extra),stop)
            self.assertEqual(len(extra)-len(c.LATER[hero]),count)
            self.assertEqual(extra[c.RANGES[hero][-1][1]-1],last)
            self.assertEqual(c.RANGES[hero][15][1]-c.RANGES[hero][15][0]+1,68)
            self.assertTrue(all(a<b and b%30==0 for a,b in c.RANGES[hero]))
        self.assertEqual(c.move("FC2D8E","2DF1"),("424220","4283"))
        self.assertEqual(c.move("7ED56D","D571"),("7ED56D","D571"))
        with self.assertRaises(ValueError):
            c.move("FC2D8E","4283")


if __name__=="__main__":
    unittest.main()
