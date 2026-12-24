"""Guard the two command hooks, spacing, timing and in-battle observations."""
import sqlite3
from contextlib import closing
import unittest

from PIL import Image

from tools import battle_techniques as t, inventory_english, shop_prompts


class BattleTechniques(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom,cls.menus,*_ = shop_prompts.build(weapons=True)
        cls.trial = t.apply(cls.menus)

    def test_reviewed_names_match_both_sources(self):
        with closing(sqlite3.connect((t.r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            for ptr,_,_,label in t.TECHNIQUES:
                rows = db.execute("SELECT name,archive_ja,archive_en FROM skill_review WHERE name_offset=?",
                                  (ptr-0xC00000,)).fetchall()
                self.assertEqual(len(rows),1)
                jp,original,en = rows[0]
                self.assertEqual((original,label),(jp,en))
        self.assertEqual(inventory_english.reviewed_names(self.rom)[67],"Hunting Bow")

    def test_frozen_parent_and_trial(self):
        self.assertEqual(t.r.sha(self.menus),t.MENUS)
        self.assertEqual(t.r.sha(self.trial),"428df26c2268b2da204f354550e5efc143aacb7a6016bddf9973c79efb7f8a79")
        self.assertEqual(self.trial[0x2380F:0x23813],self.menus[0x2380F:0x23813])
        self.assertEqual(self.trial[0x3D0280:0x3D29FA],self.menus[0x3D0280:0x3D29FA])
        self.assertEqual(sum(self.trial)&65535,int.from_bytes(self.trial[0xFFDE:0xFFE0],"little"))

    def test_guard_hooks_and_first_character_boundary(self):
        for pos,why in ((0x2380B,"command"),(0x23813,"command"),(0x3D28EC,"Demilune"),
                        (0x3FE600,"occupied"),(0x3FEE1F,"occupied")):
            modified = bytearray(self.menus)
            modified[pos] ^= 1
            with self.assertRaisesRegex(ValueError,why):
                t.edits(modified)

    def test_hunting_bow_keeps_every_pixel(self):
        regular,width = t.latin.compose("Hunting Bow",t.batch.FONT)
        self.assertEqual(width,67)
        points = t.lettering("Hunting Bow")
        self.assertEqual(len(points),len(regular))
        self.assertEqual(max(x for x,_ in points)+2,64)
        self.assertEqual(points,{(x if x<=39 else x-3,y) for x,y in regular})
        raw = t.bow()
        seen = set()
        for x in range(64):
            for y in range(16):
                pos = 144*(y//8)+16*(1+x//8)+2*(y%8)
                bit = 128>>(x%8)
                if raw[pos]&bit and not raw[pos+1]&bit:
                    seen.add((x,y))
        self.assertEqual(seen,points)

    def test_trace_covers_two_turns(self):
        events = t.expected_trace()
        self.assertEqual(len(events),54)
        self.assertEqual(len([x for x in events if " C23817 " in x]),18)
        for tick,ptr,row,cells in ((10493,"28EC",3,5),(10788,"0498",0,4),(10878,"0498",0,4),
                                   (12180,"28EC",3,5),(12349,"29F0",1,5)):
            self.assertIn(f"{tick} C23817 FD{ptr} {row} {cells}",events)

    def test_pixel_checker_rejects_ink_shadow_cost_and_cursor_changes(self):
        white,black = (222,222,222),(24,24,24)
        image = Image.new("RGB",(256,224))
        for i,name in enumerate(("Hand Axe","Tomahawk")):
            top = 31+16*i
            ink = t.lettering(name)
            for x,y in ink:
                for u,v in ((1,0),(-1,0),(0,1),(0,-1)):
                    image.putpixel((32+x+u,top+y+v),black)
            for x,y in ink:
                image.putpixel((32+x,top+y),white)
        self.assertEqual(t.verify_screen("tomahawk",image,image),{"Hand Axe":243,"Tomahawk":269})
        for color in (white,black):
            changed = image.copy()
            pixel = next((x,y) for x in range(30,112) for y in range(47,63) if image.getpixel((x,y))==color)
            changed.putpixel(pixel,(0,0,0))
            with self.assertRaisesRegex(ValueError,"Tomahawk"):
                t.verify_screen("tomahawk",image,changed)
        for pixel,color,reason in (((207,15),white,"cost"),((8,36),(247,247,214),"cursor")):
            changed = image.copy()
            changed.putpixel(pixel,color)
            with self.assertRaisesRegex(ValueError,reason):
                t.verify_screen("tomahawk",image,changed)
