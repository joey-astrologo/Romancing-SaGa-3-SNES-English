"""Regression checks for the shop glyph lists and combined menus preview."""
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image, ImageChops

from tools import batch, latin, latest, plus_check, regression as r, shop_prompts as shop


class ShopPrompts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build = shop.build(weapons=True)
        cls.rom,cls.image,cls.audit = cls.build[:3]

    def test_combined_patch_and_original_readers(self):
        self.assertEqual(self.audit["sha256"],"36aea6edaaac177906630da023e1cbecc9a5b6eb53f21579c7dd816c83c2b3b5")
        self.assertEqual(self.audit["checksum"],"1044")
        self.assertEqual(self.audit["changed_bytes"],61881)
        patch = latest.ips(self.image,self.audit["spans"])
        self.assertEqual(r.sha(patch),"ec858f3dce703f5dda4f3ef7cf3a2ef0faa69be11789a648cf3e4a8ec8e7d872")
        self.assertEqual(latest.apply(self.rom,patch),self.image)
        for a,b in ((0x5DE03,0x5DF40),(0x5A67C,0x5A69E),(0x3DFAA0,0x3DFD00)):
            self.assertEqual(self.image[a:b],self.rom[a:b])
        for pos,data in shop.edits(self.rom):
            if pos in shop.CALLS:
                self.assertEqual(self.rom[pos:pos+3],bytes.fromhex("20 03 de"))
            else:
                self.assertTrue(any(a<=pos and pos+len(data)<=b for a,b in
                                    ((0x5F960,0x5FA00),(0x16A400,0x16A700))))
                self.assertEqual(self.rom[pos:pos+len(data)],b"\xff"*len(data))
        with self.assertRaisesRegex(ValueError,"Expected Japanese"):
            shop.edits(self.image)

    def test_shared_words_and_untouched_cells(self):
        table = shop.pack()
        cells = struct.unpack_from("<29H",table)
        self.assertEqual([i for i,p in enumerate(cells) if not p],[3,4,16,17,18,19,22,26,27,28])
        self.assertEqual((cells[20],cells[21]),(cells[9],cells[11]))
        self.assertEqual(len(set(cells)-{0}),17)
        def decode(indices):
            points = set()
            for i,cell in enumerate(indices):
                start = cells[cell]-0xA400
                for j,row in enumerate(table[start:start+32]):
                    for x in range(8):
                        if row & (128>>x):
                            points.add((16*i+8*((j//8)%2)+x,8*(j//16)+j%8))
            return points
        for word,start,end,dx in (("Buy",8,20,8),("Sell",10,21,9)):
            expected = {(x-1+dx,y) for x,y in latin.compose(word,batch.FONT)[0]}
            self.assertEqual(decode([start,end]),expected)
            expected.update((x+31,y) for x,y in latin.compose("items",batch.FONT)[0])
            self.assertEqual(decode([start,start+1,12,13,14]),expected)
        with self.assertRaisesRegex(ValueError,"clipped"):
            shop.cell_data("Inventory",3,0)

    def test_selection_and_nearby_pixels(self):
        ref = Image.new("RGB",(512,448),"white")
        en = ref.copy()
        for word,left,y,color in (("Shop",92,30,(8,8,8)),("Buy",56,94,(0,0,255)),
                                  ("Sell",57,126,(8,8,8)),("items",80,94,(0,0,255)),
                                  ("items",80,126,(8,8,8))):
            for cx,cy in latin.compose(word,batch.FONT)[0]:
                for i in range(2):
                    en.putpixel((left+cx-1,y+cy*2+i),color)
        shop.verify_prompts("shop",en,ImageChops.difference(ref,en))
        with self.assertRaisesRegex(ValueError,"selection"):
            shop.verify_prompts("sell",en,ImageChops.difference(ref,en))
        en.putpixel((130,110),(8,8,8))
        with self.assertRaisesRegex(ValueError,"outside"):
            shop.verify_prompts("shop",en,ImageChops.difference(ref,en))

    def test_refusal_keeps_money_and_all_recorded_stacks(self):
        rows = [(0,"sram","8192"),(7877,"menu","00 00")]
        rows.extend((7902+i//4,"item",f"B182 {item:02X} {512*(i%4):04X}")
                    for i,item in enumerate(shop.item_fields.BUY))
        rows.extend((t,"screen",f"{key} 100 560211036A049305A706AC07C2084009FF00")
                    for t,key in shop.SCENES["poor"])
        rows.append((8260,"done","8260"))
        shop.verify_trace("poor",rows)
        for old,new in (("100 ","99 "),("FF00","0901"),("5602","5601")):
            broken = rows.copy()
            broken[-2] = (8250,"screen",rows[-2][2].replace(old,new))
            with self.assertRaisesRegex(ValueError,"transaction"):
                shop.verify_trace("poor",broken)

    def test_base_report_cannot_publish_menus(self):
        report = dict(passed=True,images={"multibank":r.sha(self.image)},ips=self.audit["ips"],
                      inventory={"english":255},effects=dict(stun=31,miss=31,blind=31),windows=14,
                      dialogue=dict(lines=98),saves=dict(writes=9,reloads=27,screens=171),
                      equipment=plus_check.core_room.CORES,mesen=plus_check.compat.ROUTES,
                      cores=[a+"-"+b for a,b in plus_check.compat.core_cases()])
        with tempfile.TemporaryDirectory() as temp,patch.object(latest,"DEST",Path(temp)):
            self.check_export(report,Path(temp))

    def check_export(self,report,dest):
        for count in (0,16):
            report["shop"] = count
            with self.assertRaisesRegex(ValueError,"Missing shop"):
                plus_check.export(self.build,report)
        self.assertFalse(list(dest.iterdir()))
        (dest/latest.ROM).write_bytes(b"existing pilot")
        report["weapons"] = {name:dict(interior=width) for name,width in
                             (("Longsword",66),("Khamsin",82),("Hand Axe",82))}
        with self.assertRaisesRegex(ValueError,"Missing shop"):
            plus_check.export(self.build,report)
        report["victories"] = {"A16":12727,"6E6":11541}
        plus_check.export(self.build,report)
        self.assertEqual((dest/latest.ROM).read_bytes(),b"existing pilot")
        self.assertEqual((dest/"RS3-English-Menus.sfc").read_bytes(),self.image)
        self.assertEqual(latest.apply(self.rom,(dest/"RS3-JP-v1.1-to-English-Menus.ips").read_bytes()),self.image)
