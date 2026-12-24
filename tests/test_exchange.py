"""Preserve both name lookups, both windows and both exits in event 84A."""
from contextlib import closing
from pathlib import Path
import sqlite3
import struct
import tempfile
import unittest

from tools import arrival, combined, exchange, exchange_check, font, latest, lettering
from tools import regression as r, sinon, tavern


class Exchange(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.args,cls.old,cls.new,cls.previous,cls.scene = exchange_check.cartridges()
        cls.rom = cls.args[0]
        cls.db = sqlite3.connect(":memory:")
        cls.addClassCleanup(cls.db.close)
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            db.backup(cls.db)
        _,cls.layout = sinon.reassemble(cls.db,cls.rom)

    def test_exchange_export(self):
        image,_,_,info = self.new
        self.assertEqual(r.sha(image),"d91a04c50951b50c7880c4692d591a6e73887ee187d9fa473c525cec703b70d3")
        self.assertEqual(info["checksum"],"C654")
        self.assertEqual(info["events"]["84A"],dict(start="FCE400",end="FCE706",size=774))
        self.assertEqual(info["directory"]["unchanged"],3068)
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            latest.export(self.rom,image,info,dest)
            self.assertEqual((dest/latest.ROM).read_bytes(),image)
            ips = (dest/latest.PATCH).read_bytes()
            self.assertEqual(len(ips),6252)
            self.assertEqual(r.sha(ips),"6b41703b0250d84d94fb2f0093c265f6d0d18f3857fc2e6b3afcbb0f7d5c3734")
            self.assertEqual(latest.apply(self.rom,ips),image)

    def test_prior_scripts_and_masks(self):
        image = self.new[0]
        self.assertEqual(self.new[3]["glyphs"],42)
        self.assertEqual(set(lettering.EXCHANGE)-set(lettering.TAVERN),{"B","E"})
        self.assertEqual(image[sinon.START:sinon.END],self.rom[sinon.START:sinon.END])
        for event,meta in self.old[3]["events"].items():
            start = int(meta["start"],16)-0xC00000
            end = self.scene.head if event=="84A" else start+meta["size"]
            self.assertEqual(image[start:end],self.old[0][start:end])
        for start,size in ((0x2DD000,40*64),(0x3A5A80,40)):
            self.assertEqual(image[start:start+size],self.old[0][start:start+size])
        self.assertEqual(len(self.scene.masks),448)
        self.assertEqual(image[exchange.MASKS:exchange.MASKS+448],self.scene.masks)

    def test_names_and_skips(self):
        s,image = self.scene,self.new[0]
        self.assertEqual(s.text,("Tom,","ya mind if I talk to","Ellen?","Thomas,","By all means."))
        self.assertEqual(s.resumes,(0x3CE527,0x3CE559))
        self.assertEqual(image[s.head-5:s.head+4],bytes.fromhex("33 33 CC 4E 02 4E 06 4A 03"))
        self.assertEqual(image[s.head+6:s.head+8],bytes([0x4E,s.join-s.head-8]))
        self.assertEqual(image[s.request_pause-7:s.request_pause-5],b"\x4A\x01")
        # Drawing a final blank would scroll the first line off for a full name.
        self.assertEqual(image[s.request_pause-3:s.request_pause+1],b"\x4E\x01\x50\x2C")
        self.assertEqual(image[s.request_pause:s.reply],self.rom[exchange.TAIL:exchange.REPLY])
        self.assertEqual(image[s.answer_pause:sinon.END+s.end_delta],self.rom[exchange.END:sinon.END])

    def test_reject_source_and_name_changes(self):
        for line,old,new in ((59720,"*NPCname $03","*NPCname $01"),(59720,"Tom,","Tim,"),
                             (59720,"*NPCname $01","*NPCname $02"),(59783,"*pause","*newline")):
            with self.subTest(line=line,old=old), self.assertRaises(ValueError), self.db:
                self.db.execute("UPDATE messages SET en_cells=replace(en_cells,?,?) WHERE line=?",(old,new,line))
                exchange.english(self.db)
        with self.assertRaisesRegex(ValueError,"default"), self.db:
            self.db.execute("UPDATE slots SET archive_en='Elle' WHERE category='characters' AND slot=1")
            exchange.english(self.db)

    def test_sizes_and_placement(self):
        s = self.scene
        for i in range(5):
            lines = tuple(t+"W" if j==i else t for j,t in enumerate(s.text))
            with self.assertRaisesRegex(ValueError,"widths"):
                exchange.compile_event(self.rom,self.previous,lines,lettering.EXCHANGE)
        for pos in (exchange.HEAD,arrival.TARGET+773,exchange.MASKS+447):
            bad = bytearray(self.rom)
            bad[pos] ^= 1
            with self.assertRaises(ValueError):
                exchange.compile_event(bad,self.previous,s.text,lettering.EXCHANGE)
        with self.assertRaisesRegex(ValueError,"arrival"):
            combined.build(*self.args,exchange_lines=s.text)

    def test_six_routes_and_default_names(self):
        for hero,(_,actor,_) in tavern.ROUTES.items():
            for keep in (False,True):
                original = list(sinon.expected_steps(self.rom,self.layout,actor,keep))
                steps = list(self.scene.translate_steps(original))
                self.assertEqual(len(steps),len(original))
                self.assertEqual("FCE525 4A" in steps,hero=="thomas")
                self.assertEqual("FCE52B 50" in steps,hero!="thomas")
                self.assertEqual(steps.count("FCE557 4A"),1)
                self.assertEqual([x for x in steps if not x.startswith("FC")],
                                 [x for x in original if not x.startswith("FC")])
                for entry in steps:
                    if entry.startswith("FC"):
                        addr,code = entry.split()
                        self.assertEqual(self.new[0][int(addr,16)-0xC00000],int(code,16))

    def test_overlapping_windows(self):
        def capture(lines,blocks,start,tick):
            page = combined.LetteredPage(lines,(),glyphs=lettering.EXCHANGE)
            data = bytearray(struct.pack("<H",tick))
            for row,line in enumerate(lines):
                patterns = font.tiles(page.ink(line),9,limit=9)
                for i in range(36):
                    half,col = divmod(i,18)
                    n = col//2
                    tile = 0x2400+font.block_tile(start+n)+col%2+16*half if n<blocks[row] else 0
                    data.extend(struct.pack("<H",tile)+patterns[i*16:i*16+16])
                start += blocks[row]
            return data
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            shots = {"19CC":100,"19E2":150}
            lower = capture(self.scene.text[:3],(3,8,4),0,100)
            (d/"19CC.bin").write_bytes(lower)
            lower[:2] = struct.pack("<H",150)
            (d/"lower.bin").write_bytes(lower)
            (d/"19E2.bin").write_bytes(capture(("By all means.","",""),(9,0,0),16,150))
            (d/"names.bin").write_bytes(struct.pack("<192H",*range(256,448)))
            (d/"stack.tsv").write_text("80 1 FCE559 E706 D570\n")
            def verify():
                self.scene.verify_windows(d,shots,self.rom,"julian",False)
            verify()
            for name,error in (("lower.bin","disturbed"),("19CC.bin","pattern"),("19E2.bin","pattern"),
                               ("names.bin","masks"),("stack.tsv","length")):
                path = d/name
                saved = path.read_bytes()
                path.write_bytes(saved[:-2]+bytes((saved[-2]^1,saved[-1])))
                with self.subTest(name=name), self.assertRaisesRegex(ValueError,error):
                    verify()
                path.write_bytes(saved)
