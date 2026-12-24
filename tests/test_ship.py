"""Live name and place calls in the ship conversation, including both exits."""
from contextlib import closing
from pathlib import Path
import sqlite3
import struct
import tempfile
import unittest

from tools import arrival, combined, exchange, font, latest, lettering, name_window
from tools import regression as r, ship, ship_check, sinon, tavern


class Ship(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.args,cls.old,cls.new,cls.previous,cls.scene = ship_check.cartridges()
        cls.rom = cls.args[0]
        cls.db = sqlite3.connect(":memory:")
        cls.addClassCleanup(cls.db.close)
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            db.backup(cls.db)
        _,cls.layout = sinon.reassemble(cls.db,cls.rom)

    def test_ship_export(self):
        image,_,_,info = self.new
        self.assertEqual(r.sha(image),"3c2adde45a791087b65368e5ffe7108deec737113660a0c75b233157573cbb90")
        self.assertEqual(info["checksum"],"3FF7")
        self.assertEqual(info["events"]["84A"],dict(start="FCE400",end="FCE7BC",size=956))
        self.assertEqual(info["directory"]["unchanged"],3068)
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            latest.export(self.rom,image,info,dest)
            self.assertEqual((dest/latest.ROM).read_bytes(),image)
            ips = (dest/latest.PATCH).read_bytes()
            self.assertEqual(len(ips),7323)
            self.assertEqual(r.sha(ips),"392f4eddb87158c918798469ce3b891635afac329ee1806fb9356e01a2754696")
            self.assertEqual(latest.apply(self.rom,ips),image)

    def test_preserve_original_table_and_later_dialogue(self):
        s,image = self.scene,self.new[0]
        self.assertEqual(self.new[3]["glyphs"],43)
        self.assertEqual(set(lettering.SHIP)-set(lettering.EXCHANGE),{"O"})
        for event,meta in self.old[3]["events"].items():
            start = int(meta["start"],16)-0xC00000
            end = s.at(ship.START) if event=="84A" else start+meta["size"]
            self.assertEqual(image[start:end],self.old[0][start:end])
        for start,n in ((sinon.START,567),(0x3D1DC0,260),(0x2DD000,42*64),(0x3A5A80,42),(exchange.MASKS,448)):
            self.assertEqual(image[start:start+n],self.old[0][start:start+n])
        for start,end in ((ship.NEWS,ship.REPLY),(ship.END,sinon.END)):
            self.assertEqual(image[s.at(start):s.at(end)],self.rom[start:end])
        self.assertEqual(image[ship.MASKS:exchange.MASKS],s.ship_masks)
        self.assertEqual(len(s.ship_masks),704)

    def test_steam_word_order_and_pixel_boundaries(self):
        s = self.scene
        self.assertEqual(s.news,("Ellen,","I heard a ship from Yarmouth","docked in Myules.","Okay...","So what?"))
        self.assertEqual([s.at(i) for i in (ship.NEWS,ship.OKAY,ship.END)],[0x3CE6E7,0x3CE702,0x3CE713])
        self.assertEqual(s.ship_resumes[3:],(0x3CE6AC,0x3CE6CF,0x3CE6E0))
        for back,token in zip(s.ship_resumes[3:],(b"\x4A\x01",b"\x3B\x19",b"\x3B\x09")):
            self.assertEqual(self.new[0][back-2:back],token)
        for i,count,start in ((1,10,192),(2,7,448)):
            row = name_window.default_masks(s.news[i],lettering.SHIP,count)
            self.assertEqual(s.ship_masks[start:start+256],row[-256:])
        self.assertEqual(len(s.ship_indices("julian",False)),55)
        self.assertEqual(len(s.ship_indices("ellen",False)),56)
        self.assertEqual(s.ship_indices("ellen",True),s.ship_indices("julian",False))

    def test_routes_and_place_expansions(self):
        for hero,(_,actor,_) in tavern.ROUTES.items():
            for keep in (True,False):
                steps = list(sinon.expected_steps(self.rom,self.layout,actor,keep))
                trial = list(self.scene.translate_steps(steps))
                self.assertEqual(len(trial),len(steps))
                self.assertEqual([s for s in trial if not s.startswith("FC")],
                                 [s for s in steps if not s.startswith("FC")])
                for entry in trial:
                    if entry.startswith("FC"):
                        addr,code = entry.split()
                        self.assertEqual(self.new[0][int(addr,16)-0xC00000],int(code,16))
                if hero in ("thomas","sarah"):
                    self.assertFalse(self.scene.ship_indices(hero,keep))
                    self.assertEqual(steps[-1][-2:],trial[-1][-2:])
                    self.assertNotIn("capture 1AA2",trial)
                    continue
                for pc,raw in (("FCE6CD","A5 E5 A0 8E"),("FCE6DE","A1 B5 AA 8E")):
                    i = trial.index(pc+" 3B")
                    self.assertEqual(trial[i+1:i+5],[f"{0x7ED56D+j:06X} {b}" for j,b in enumerate(raw.split())])
                self.assertEqual(trial[-1],"FCE7B9 32")

    def test_reject_wrong_slots_and_controls(self):
        for line,old,new in ((59844,"*place $19","*place $09"),(59844,"*NPCname $01","*NPCname $02"),
                             (59864,"*pause","*newline")):
            with self.subTest(line=line), self.assertRaises(ValueError), self.db:
                self.db.execute("UPDATE messages SET en_cells=replace(en_cells,?,?) WHERE line=?",(old,new,line))
                ship.english(self.db)
        with self.assertRaisesRegex(ValueError,"port"), self.db:
            self.db.execute("UPDATE slots SET archive_en='Other' WHERE category='places' AND slot=25")
            ship.english(self.db)

    def test_reject_unsafe_space_and_wrong_widths(self):
        for pos in (0x3D1EBA,0x3D1E1A,ship.FROM+1,ship.MASKS,arrival.TARGET+955):
            bad = bytearray(self.rom)
            bad[pos] ^= 1
            with self.subTest(pos=pos), self.assertRaises(ValueError):
                ship.compile_event(bad,self.previous,self.scene.news,lettering.SHIP)
        for i in range(5):
            lines = tuple(line+"W" if i==j else line for j,line in enumerate(self.scene.news))
            with self.assertRaisesRegex(ValueError,"widths"):
                ship.compile_event(self.rom,self.previous,lines,lettering.SHIP)
        with self.assertRaisesRegex(ValueError,"alphabet"):
            ship.compile_event(self.rom,self.previous,self.scene.news,lettering.EXCHANGE)
        with self.assertRaisesRegex(ValueError,"kitchen"):
            combined.build(*self.args,ship_lines=self.scene.news)

    def test_overlapping_tiles_and_port_masks(self):
        def capture(tick,lines,counts,slots,height,first):
            page = combined.LetteredPage(lines,(),glyphs=lettering.SHIP)
            result = bytearray(struct.pack("<H",tick))
            for row in range(height):
                ink = page.ink(lines[row] if row<len(lines) else "")
                patterns = font.tiles(ink,slots,limit=slots)
                for i in range(slots*4):
                    half,col = divmod(i,slots*2)
                    tile = 0x2400+font.block_tile(first+col//2)+col%2+16*half
                    result.extend(struct.pack("<H",tile)+patterns[16*i:16*i+16])
                if row<len(counts):
                    first += counts[row]
            return result
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            shots = {"1AA2":100,"1AB4":140,"1ABA":170}
            for i,(key,tick) in enumerate(shots.items()):
                (d/(key+"-lower.bin")).write_bytes(capture(tick,self.scene.news[:3],(4,10,14),14,4,0))
                if i:
                    (d/(key+".bin")).write_bytes(capture(tick,self.scene.news[3:3+i],(6,4),9,3,30))
            (d/"ship.bin").write_bytes(struct.pack("<704H",*range(704)))
            (d/"stack.tsv").write_text("1 1 FCE6AC E7BC D570\n2 1 FCE6CF E7BC D571\n3 1 FCE6E0 E7BC D571\n")
            def verify():
                self.scene.verify_ship(d,shots,self.rom,"julian",False)
            verify()
            for key,error in (("1AA2-lower.bin","pattern"),("1ABA-lower.bin","disturbed"),
                              ("1AB4.bin","pattern"),("ship.bin","mask"),("stack.tsv","stack")):
                path = d/key
                saved = path.read_bytes()
                path.write_bytes(saved[:-2]+bytes((saved[-2]^1,saved[-1])))
                with self.subTest(key=key), self.assertRaisesRegex(ValueError,error):
                    verify()
                path.write_bytes(saved)

    def test_reject_reordered_or_late_place_reads(self):
        with tempfile.TemporaryDirectory() as tmp:
            before,after = (Path(tmp)/key for key in ("before","after"))
            for d in (before,after):
                (d/"sinon").mkdir(parents=True)
            def lookup(t,pc):
                rows = [f"{t} {pc} 3B 0000 040E"]
                rows.extend(f"{t+1+i} {0x7ED56D+i:06X} {v} 0000 040E"
                            for i,v in enumerate(("A5","E5","A0","8E")))
                return rows
            def draws(t,pc):
                return [f"{t+i} {pc+i:06X} 50 0000 040E" for i in range(6)]
            old = lookup(10,"FCE6AA")+draws(16,0xFCE6AC)
            new = draws(10,0xFCE6AF)+lookup(16,"FCE6CD")
            (before/"sinon/steps.tsv").write_text("\n".join(old+["39 FCE6C2 2C 0000 040E","45 capture 1AA2"]))
            rows = "\n".join(new+["39 FCE6E7 2C 0000 040E","45 capture 1AA2"])
            def compare(data):
                (after/"sinon/steps.tsv").write_text(data)
                ship_check.compare_steps(before,after,self.previous,self.scene)
            compare(rows)
            for old,new in (("16 ","17 "),("A5","A1"),("6CD","6DE"),("39 ","40 "),("45 ","46 ")):
                with self.assertRaises(ValueError):
                    compare(rows.replace(old,new))
