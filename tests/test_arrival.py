"""The two translated tavern windows must hand control back to stock dialogue."""
from pathlib import Path
import tempfile
import unittest

from tools import arrival, arrival_check, combined, font, latin, latest, lettering
from tools import opening_english, regression as r, sinon


class Arrival(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.args,cls.old,cls.new,cls.scene = arrival_check.cartridges()
        cls.rom = cls.args[0]

    def test_arrival_export(self):
        image,_,_,info = self.new
        self.assertEqual(r.sha(image),"17a088187bc1a8dcdd5498aa7e0c3e0cdb81ab1909588abb34771bcf59616217")
        self.assertEqual(info["checksum"],"DE22")
        self.assertEqual(info["events"]["84A"],dict(start="FCE400",end="FCE6D2",size=722))
        self.assertEqual(info["directory"]["unchanged"],3068)
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            latest.export(self.rom,image,info,dest)
            self.assertEqual((dest/latest.ROM).read_bytes(),image)
            ips = (dest/latest.PATCH).read_bytes()
            self.assertEqual(r.sha(ips),"f17e6a8995fa19d89722c9fa631c121cb6a90a273362f194568beb2d529cc46f")
            self.assertEqual(latest.apply(self.rom,ips),image)

    def test_previous_scripts_and_font_unchanged(self):
        self.assertEqual(self.new[1:3],self.old[1:3])
        for event,meta in self.old[3]["events"].items():
            self.assertEqual(self.new[3]["events"][event],meta)
            start = int(meta["start"],16)-0xC00000
            self.assertEqual(self.new[0][start:start+meta["size"]],self.old[0][start:start+meta["size"]])
        for start,size in ((0x2DD000,38*64),(0x3A5A80,38),(sinon.START,567)):
            self.assertEqual(self.new[0][start:start+size],self.old[0][start:start+size])
        self.assertEqual(self.new[3]["glyphs"],40)
        self.assertEqual(set(lettering.TAVERN)-set(lettering.EXTENDED),{"M","D"})

    def test_only_two_text_runs_change(self):
        s = self.scene
        self.assertEqual([latin.compose(l,lettering.TAVERN)[1] for l in s.lines],[124,201,198,131])
        self.assertEqual((len(s.welcome),len(s.rain),len(s.indices)),(9,38,162))
        self.assertEqual([i for i,t in enumerate(s.rain) if t==b"\x24"],[13,27])
        image = self.new[0]
        self.assertEqual(image[arrival.TARGET:s.start],self.rom[sinon.START:arrival.GREETING])
        self.assertEqual(image[s.pause:s.weather],self.rom[arrival.PAUSE:arrival.WEATHER])
        self.assertEqual(image[s.wait:s.wait+3],b"\x2B\x08\x2C")
        self.assertEqual(image[s.wait:sinon.END+s.delta],self.rom[arrival.WAIT:sinon.END])
        self.assertEqual(s.delta,0xCB6F)

    def test_wrong_glyphs_width_and_placement(self):
        s = self.scene
        with self.assertRaisesRegex(ValueError,"alphabet"):
            arrival.compile_event(self.rom,s.lines,lettering.EXTENDED)
        for i in range(4):
            with self.subTest(i=i), self.assertRaisesRegex(ValueError,"width"):
                arrival.compile_event(self.rom,tuple(t+"WWW" if j==i else t for j,t in enumerate(s.lines)),
                                      lettering.TAVERN)
        for pos,error in ((arrival.TARGET,"Unsafe"),(arrival.WAIT,"84A")):
            bad = bytearray(self.rom)
            bad[pos] ^= 1
            with self.assertRaisesRegex(ValueError,error):
                arrival.compile_event(bad,s.lines,lettering.TAVERN)
        with self.assertRaisesRegex(ValueError,"ride"):
            combined.build(*self.args,arrival_lines=s.lines)

    def test_gate_and_caller_addresses(self):
        inputs = [(1,"event","84A FC E400 E6D2"),(2,"read","FCE52D 4A"),(3,"read","7ED56D 85"),
                  (4,"gate","E5DC CA"),(4,"caller","84B 84A FCE5DF 02"),(5,"read","FC1B92 2C")]
        self.assertEqual(self.scene.original_trace(inputs),[
            (1,"event","84A FC 192C 1B63"),(2,"read","FC19BE 4A"),inputs[2],
            (4,"gate","1A6D CA"),(4,"caller","84B 84A FC1A70 02"),inputs[-1]])
        for key,value in (("event","84A FC E400 E6D1"),("gate","E400 AA"),("caller","84C 84A FCE6D2 00")):
            with self.assertRaises(ValueError):
                self.scene.original_trace([(1,key,value)])

    def test_shifted_input_or_wrong_window(self):
        ref = ["10 FC1944 FB 0040 0309 0000 29E2","19 FC1950 2C 0040 0309 0008 29F2"]
        trial = ["10 FCE418 50 0040 0309 0000 29E2","19 FCE43E 2C 0040 0309 0100 2A22"]
        arrival_check.compare_steps(ref,trial)
        for i,old,new in ((0,"29E2","29E4"),(1,"19 ","20 "),(1,"0309","040E")):
            changed = trial.copy()
            changed[i] = changed[i].replace(old,new)
            with self.assertRaises(ValueError):
                arrival_check.compare_steps(ref,changed)

    def test_wide_window_checks_last_tile_and_blank_row(self):
        page = combined.LetteredPage(("W",),(),glyphs=lettering.TAVERN)
        data = bytearray(b"\x01\x00")
        for row in range(4):
            pattern = font.tiles(page.ink("W" if row==0 else ""),14,limit=14)
            for i in range(56):
                tile = 0x2480+(i%2)+16*(i//28)
                data.extend(tile.to_bytes(2,"little")+pattern[i*16:i*16+16])
        self.assertEqual(opening_english.verify_tiles(data,page,(1,),slots=14,height=4),1)
        data[-1] ^= 1
        with self.assertRaisesRegex(ValueError,"pattern"):
            opening_english.verify_tiles(data,page,(1,),slots=14,height=4)
