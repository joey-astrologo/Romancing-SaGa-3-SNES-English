"""Monika's ride must fit the stock window and keep both transfer paths."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import cartridge, combined, latest, latin, lettering, regression as r, ride, ride_check, selector


class RideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.args, cls.old, cls.new, cls.speech = ride_check.cartridges()

    def test_three_event_round_trip(self):
        image, _, _, info = self.new
        self.assertEqual(r.sha(image), "4282718c39883995643eef19e9e191f816225371cd885d2eca78f0bccdb9051e")
        self.assertEqual(info["checksum"], "056F")
        self.assertEqual(info["stock_ranges"], 3072)
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp)
            latest.export(self.args[0],image,info,dest)
            self.assertEqual((dest/latest.ROM).read_bytes(), image)
            ips = (dest/latest.PATCH).read_bytes()
            self.assertEqual(r.sha(ips), "63481d80d679e803045180b56f51088521a94c56b3030f53fc5b63664950a17e")
            self.assertEqual(latest.apply(self.args[0],ips),image)

    def test_addresses_and_alphabet(self):
        image,records,pages,info = self.new
        self.assertEqual((records,pages),self.old[1:3])
        self.assertEqual(info["directory"]["unchanged"],3069)
        self.assertEqual(info["glyphs"],38)
        self.assertEqual(image[selector.TABLE:selector.TABLE+21],selector.encode([
            (0x401,0x3A5840,0x3A58D7),(0x846,0x3CE060,0x3CE3F1),(0x849,0x3A5E80,0x3A5F92)]))
        self.assertEqual(image[0x2DD000:0x2DD900],self.old[0][0x3CE400:0x3CED00])
        self.assertEqual(image[0x3A5A00:0x3A5AA4],self.old[0][0x3A5A00:0x3A5AA4])
        widths,masks = cartridge.alphabet({c:lettering.EXTENDED[c] for c in "Yv"})
        self.assertEqual(image[0x3A5AA4:0x3A5AA6],widths)
        self.assertEqual(image[0x2DD900:0x2DD980],masks)
        self.assertEqual(image[0x2DD980:0x2DF000],b"\xff"*(90*64))

    def test_window_and_timed_exit(self):
        rom = self.args[0]
        data = self.new[0][0x3A5E80:0x3A5F92]
        self.assertEqual(data,self.speech.data)
        self.assertEqual(data[:8],rom[0x3C1867:0x3C186F])
        self.assertEqual(data[8:109],b"".join(self.speech.tokens))
        self.assertEqual(data[109:111],b"\x2b\x3f")
        self.assertEqual(data[111:],rom[0x3C1889:0x3C192C])
        self.assertEqual(len(self.speech.tokens)+2*data[110],21+2*rom[0x3C1888])
        self.assertEqual([latin.compose(t,lettering.EXTENDED)[1] for t in self.speech.lines],[58,139,114])
        self.assertEqual([i for i,t in enumerate(self.speech.tokens) if t==b"\x24"],[5])
        self.assertEqual(sum(len(t)-1 for t in self.speech.tokens),78)

    def test_reject_bad_text_or_location(self):
        rom,lines = self.args[0],self.speech.lines
        with self.assertRaisesRegex(ValueError,"Incomplete"):
            ride.compile_event(rom,lines,lettering.BOLD)
        with self.assertRaisesRegex(ValueError,"widths"):
            ride.compile_event(rom,(lines[0],lines[1]+"WW",lines[2]),lettering.EXTENDED)
        with self.assertRaisesRegex(ValueError,"integrated"):
            combined.build(*self.args,face=lettering.BOLD,ride_lines=lines)
        altered = bytearray(rom)
        altered[ride.TARGET] = 0
        with self.assertRaisesRegex(ValueError,"Unsafe"):
            ride.compile_event(altered,lines,lettering.EXTENDED)
        altered[ride.WAIT+1] = 0
        with self.assertRaisesRegex(ValueError,"849"):
            ride.compile_event(altered,lines,lettering.EXTENDED)

    def test_wrong_pointer_or_branch_cannot_be_normalized(self):
        for kind,value in (("event","849 FA 5E80 5F91"),("caller","84A 849 FA5F91 00"),
                           ("event","401 FA 5841 58D7")):
            with self.assertRaises(ValueError):
                ride.original_trace([(1,kind,value)],monika=True)
