"""The two English pilots must coexist without changing the original game data."""
from contextlib import closing
from pathlib import Path
import sqlite3
import struct
import tempfile
import unittest
from unittest.mock import patch

from tools import cartridge, combined, finale, regression as reg, relocation, savegame, sfc


class CombinedCartridge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom, layout, room = reg.verify_db(reg.rom_bytes())
        with closing(sqlite3.connect((reg.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            study = reg.opening_fit.measure(db,rom,layout)
            lines = reg.font.english(db)
        cls.args = rom, layout, study, room, lines
        cls.image, cls.records, cls.pages, cls.report = combined.build(*cls.args)

    def test_audit(self):
        self.assertEqual(reg.sha(self.image),"af71864dd09aa08542766a5a1f0ca553717c99242dcdf1b2367cd3a25dac164e")
        self.assertEqual(struct.unpack_from("<HH",self.image,0xFFDC),(0x1B70,0xE48F))
        self.assertEqual(sum(self.image)&65535,0xE48F)
        self.assertEqual(self.report["stock_ranges"],3072)
        self.assertEqual(self.report["changed_bytes"],3951)
        self.assertEqual(self.report["events"],{
            "401":dict(start="FA5840",end="FA58D7",size=151),
            "846":dict(start="FCE060",end="FCE3F1",size=913)})
        original = self.args[0]
        restored = bytearray(self.image)
        for pos,size in ((0x1B86,4),(0xFFDC,4),(0x3A5800,59),(0x3A5840,151),(0x3A5A00,128),
                         (0x3A5A80,36),(0x3A5AC0,385),(0x3CE060,913),(0x3CE400,2304),(0x3F1FF7,5)):
            restored[pos:pos+size] = original[pos:pos+size]
        self.assertEqual(restored,original)
        self.assertEqual(reg.sha(original),sfc.SHA256)

    def test_selector_destinations_and_fallthrough(self):
        self.assertEqual(self.image[0x1B86:0x1B8A],bytes.fromhex("22 00 58 FA"))
        self.assertEqual(self.image[0x3F1FF7:0x3F1FFC],bytes.fromhex("5C C0 5A FA EA"))
        code = self.image[0x3A5800:0x3A583B]
        self.assertEqual(code[:6],bytes.fromhex("85 7B 08 48 A5 8D"))
        # Both BNE destinations and the BRA after the room override.
        self.assertEqual([pc+2+code[pc+1] for pc in (9,29,34)],[31,54,54])
        self.assertEqual(code[54:],bytes.fromhex("68 28 E2 20 6B"))
        for event in range(3072):
            pc = 6
            target = None
            while pc < 54:
                self.assertEqual((code[pc],code[pc+3]),(0xC9,0xD0))
                if event == struct.unpack_from("<H",code,pc+1)[0]:
                    target = (code[pc+18],struct.unpack_from("<H",code,pc+6)[0],
                              struct.unpack_from("<H",code,pc+11)[0])
                    break
                pc += 5+code[pc+4]
            self.assertEqual(target,{0x401:(0xFA,0x5840,0x58D7),0x846:(0xFC,0xE060,0xE3F1)}.get(event))

    def test_opening_unchanged(self):
        original,pages,_ = finale.build(*self.args[:3])
        self.assertEqual(pages,self.pages)
        for a,b in ((0x3CE060,0x3CE3F1),(0x3CE400,0x3CEC40),(0x3A5A00,0x3A5AA1)):
            self.assertEqual(self.image[a:b],original[a:b])
        self.assertEqual(self.image[0x3CE030:0x3CE060],b"\xff"*48)

    def test_room_remapping_preserves_every_glyph_and_control(self):
        rom,_,_,layout,lines = self.args
        old,records,_ = cartridge.build(rom,layout,lines)
        self.assertEqual(len(self.records),len(records))
        used = set()
        for (p,n,a),(q,m,b) in zip(records,self.records):
            self.assertEqual((p,n,a.op),(q,m,b.op))
            for prev,now in zip(old[p:p+n],self.image[q:q+n]):
                if a.op!="latin" or prev<128:
                    self.assertEqual(prev,now)
                    continue
                i,j = prev-128,now-128
                used.add(j)
                self.assertEqual(old[0x3A59E0+i],self.image[0x3A5A80+j])
                x,y = 0x3A5A00+i*64,0x3CE400+j*64
                self.assertEqual(old[x:x+64],self.image[y:y+64])
        self.assertEqual(len(used),23)
        self.assertEqual(used-set(range(33)),{33,34,35})

    def test_reject_overlap_and_duplicate_ids(self):
        for address in (0x3A5AA4,0x3A5F00):
            with patch.object(cartridge,"COMBINED_CODE",address), self.assertRaisesRegex(ValueError,"overlap"):
                combined.build(*self.args)
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            relocation.selector(0x401,0x3A5840,0x3A58D7,(0x401,0x3CE060,0x3CE3F1))
        with self.assertRaisesRegex(ValueError,"pristine"):
            combined.build(self.image,*self.args[1:])

    def test_pair_inventory_and_failures(self):
        self.assertEqual(len(list(combined.pair_keys((),()))),15)
        pairs = list(combined.pair_keys(reg.LIBRETRO,reg.fills()))
        self.assertEqual(len(set(pairs)),39)
        report = {"combined":{"sha256":"both"},"english":{"sha256":"room"},"cases":{}}
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with self.assertRaisesRegex(ValueError,"mismatched"):
                combined.verify_pairs(root,report,reg.read_trace,(),())
            for key,digest in (("mesen-english-wait","room"),("mesen-combined-english-wait","both")):
                report["cases"][key] = dict(rom=digest,comparisons=3,sram="FF",reference="mesen-english-wait")
                (root/key).mkdir()
                (root/key/"trace.tsv").write_text("1\tevent\t401\n")
            (root/"mesen-english-wait/prompt.bin").write_bytes(b"one")
            with self.assertRaisesRegex(ValueError,"tile"):
                combined.verify_pairs(root,report,reg.read_trace,(),())
            (root/"mesen-english-wait/trace.tsv").write_text("2\tevent\t401\n")
            with self.assertRaisesRegex(ValueError,"trace row"):
                combined.verify_pairs(root,report,reg.read_trace,(),())

    def test_save_routes(self):
        loads = list(savegame.combined_loads())
        self.assertEqual(len(loads),27)
        self.assertEqual(len(set(loads)),27)
        self.assertFalse(set(loads).intersection(savegame.loads()))
        for a in reg.LIBRETRO:
            for b in reg.LIBRETRO:
                self.assertIn((a,b,"combined","japanese"),loads)
                self.assertIn((a,b,"japanese","combined"),loads)
            for src,dst in (("english","combined"),("combined","combined"),("combined","english")):
                self.assertIn((a,a,src,dst),loads)
