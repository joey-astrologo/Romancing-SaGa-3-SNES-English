"""Independent menu cell decoding, compact shield labels and build boundaries."""
from pathlib import Path
import struct
import tempfile
import unittest

from PIL import Image

from tools import ability, batch, command_preview, item_stats as stats, item_stats_check as replay
from tools import inventory_check as inv, keyboard_preview, latest, latin, regression as r


class ItemStats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent,cls.trial = command_preview.builds()
        cls.rom,cls.image,cls.audit = cls.trial[:3]
        cls.refs = replay.patterns(cls.rom)

    def test_cartridge_and_patch(self):
        self.assertEqual(self.audit["sha256"],"473f60784d08cef117f89546904ed2d9de904650d4ff83d295c2e4fd0bd41b5f")
        self.assertEqual(self.audit["checksum"],"0C22")
        self.assertEqual(self.audit["changed_bytes"],65499)
        self.assertEqual(self.audit["passages"],99)
        patch=latest.ips(self.image,self.audit["spans"])
        self.assertEqual(r.sha(patch),"dd7a61c0faf5a1259c8e5fc4361af8e9a7cbc6829c8d5084b0a40897c5dfee41")
        self.assertEqual(latest.apply(self.rom,patch),self.image)
        with tempfile.TemporaryDirectory() as tmp,self.assertRaises(FileNotFoundError):
            command_preview.export(Path(tmp),self.parent,self.trial)

    def test_profile_and_equipment_timing_regression(self):
        for pos in (0x5D5FA,0x5591F,0x5341E):
            self.assertEqual(self.image[pos:pos+3],self.rom[pos:pos+3])
        self.assertEqual(set(stats.CALLS),{0x55939,0x57272,0x5A67C,0x56DBB,0x56FEC,0x57098})
        for address,offset in stats.CALLS.items():
            self.assertEqual(self.image[address:address+3],struct.pack("<BH",32,0x2E00+offset))
        with self.assertRaisesRegex(ValueError,"Missing shop"):
            stats.edits(self.rom)
        with self.assertRaisesRegex(ValueError,"storage in use"):
            stats.edits(self.image)

    def ink(self,indices):
        points = set()
        for i,index in enumerate(indices):
            base = 0x160000+struct.unpack_from("<H",self.image,stats.TABLE+2*index)[0]
            self.assertGreaterEqual(base,stats.TABLE+160)
            self.assertLessEqual(base+32,stats.TABLE+len(stats.pack()))
            for y in range(16):
                for x in range(16):
                    data=self.image[base+(y//8)*16+(x//8)*8+y%8]
                    if data & (0x80>>(x%8)):
                        points.add((x+16*i,y))
        return points

    def test_evasion_shield_uses_only_first_two_tiles(self):
        expected=set(latin.compose("Evade",batch.FONT)[0])
        self.assertEqual(self.ink([14,15]),expected)
        self.assertEqual(self.ink([14,15,16]),expected)
        self.assertEqual(max(x for x,_ in expected),30)

    def test_damage_types_and_ailments(self):
        for off,text in enumerate(("Sl","Bl","Pi","Sh","Ht","Cl","Lt","St")):
            glyphs,width=latin.compose(text,batch.FONT)
            self.assertEqual(self.ink([36+off]),{(x+(16-width)//2,y) for x,y in glyphs})
        for i,(word,n) in enumerate((("KO",2),("Stone",2),("Para",2),("Sleep",2),
                                     ("Blind",2),("Mind",2),("Ps",1),("Stun",3))):
            points,width=latin.compose(word,batch.FONT)
            self.assertEqual(self.ink(range(48+4*i,48+4*i+n)),{(x+(16*n-width)//2,y) for x,y in points})

    def test_reject_clipping_palette_and_value_changes(self):
        old=Image.new("RGB",(512,448),"white")
        new=old.copy()
        for x,y in inv.ink(self.rom,[0x2119,0x21B0,0x2232,0xFA]):
            old.putpixel((16+x,318+y),(8,8,8))
        for x,y in self.ink([0,1,5,6]):
            pixel = (16+x,318+2*y)
            new.putpixel(pixel,(8,8,8))
            new.putpixel((pixel[0],pixel[1]+1),(8,8,8))
        self.assertEqual(replay.verify_frame("buy",old,new,self.refs,store=True),["Wpn ATK"])
        for p,c in ((pixel,(255,255,255)),(pixel,(255,0,0)),((105,330),(0,0,255))):
            bad=new.copy()
            bad.putpixel(p,c)
            with self.assertRaises(ValueError):
                replay.verify_frame("buy",old,bad,self.refs,store=True)

    def test_rotating_axe_at_bottom_scanline(self):
        screen=Image.new("RGB",(256,224))
        # 27 handle pixels touch scanline 182, plus 106 blade pixels.
        handle={(1,i) for i in range(1,14)}|{(2,i) for i in range(1,14)}|{(3,13)}
        blade=[(x,y) for x in range(4,15) for y in range(15)][:106]
        for points,color in ((handle,(173,99,33)),(blade,(247,247,214))):
            for x,y in points:
                screen.putpixel((88+x,169+y),color)
        self.assertEqual(len(ability.axe_pattern(screen)),225)
        screen.putpixel((91,182),(0,0,0))
        with self.assertRaisesRegex(ValueError,"handle"):
            ability.axe_pattern(screen)

    def test_separate_keyboard_patch(self):
        rom,image,audit=keyboard_preview.build()
        self.assertEqual(audit["sha256"],"fbe2abe458e9e09b3d1027bba368b4d91854fa43f7ce8a971f0720406002e3ad")
        self.assertEqual(audit["menus"],self.parent[2]["sha256"])
        self.assertEqual(latest.apply(rom,latest.ips(image,audit["spans"])),image)
        self.assertEqual(self.image[0x3F2001:0x3F2006],rom[0x3F2001:0x3F2006])
        self.assertNotEqual(image[0x3F2001:0x3F2006],rom[0x3F2001:0x3F2006])
