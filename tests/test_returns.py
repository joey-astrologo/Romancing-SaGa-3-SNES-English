"""Address-based rendering after a script call."""
import json
from pathlib import Path
import tempfile
import unittest

from tools import cartridge, regression as r, relocation, return_check as replay


class Ranges(unittest.TestCase):
    def test_post_fetch_and_exclusive_end(self):
        a = 0xFCE060
        self.assertEqual(cartridge.span_table(a,a+20,[(a,a+4),(a+8,a+20)]),
                         bytes.fromhex("61 E0 65 E0 69 E0 75 E0"))

    def test_invalid_intervals(self):
        a = 0xFCE060
        for spans in ([],[(a-1,a)],[(a,a)],[(a,a+11)],[(a,a+6),(a+5,a+9)],
                      [(a+4,a+6),(a,a+2)]):
            with self.assertRaises(ValueError):
                cartridge.span_table(a,a+10,spans)
        for start,end in ((0xFBFF00,a),(a,0xFD0000),(a,0xFCFFFD)):
            with self.assertRaises(ValueError):
                cartridge.span_table(start,end,[(a,a+1)])
        with self.assertRaises(ValueError):
            cartridge.assemble(script_ranges=(a,a+10,[(a,a+1)]),combined=True)

    def test_skip_is_not_a_marker(self):
        self.assertEqual(list(replay.dispatches(bytes.fromhex("50 80 24 52 81 82 4E 01 50"))),
                         [0,2,3,6])
        for hexdata in ("50","50 51 80","4E 02 50","50 FF","60 80"):
            with self.assertRaises(ValueError):
                list(replay.dispatches(bytes.fromhex(hexdata)))

    def test_stock_renderer_must_receive_gap_and_ram(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            (path/"windows.tsv").write_text(
                "8162 B4C glyph FCE0CF BC\n8628 B4C glyph FCE124 21\n"
                "8807 B4C glyph FCE133 9F\n9104 B4C glyph 7ED56E 91\n")
            stock = path/"stock.tsv"
            markers = {0xFCE0CF,0xFCE133}
            stock.write_text("8628 FCE124\n9104 7ED56E\n")
            self.assertEqual(replay.routes(path,markers,0xB4C),(["9104 B4C glyph 7ED56E 91"],2))
            with self.assertRaisesRegex(ValueError,"event ID"):
                replay.routes(path,markers,0x631)
            replay.routes(path,markers,{0xFCE0CF:0xB4C,0xFCE133:0xB4C})
            with self.assertRaisesRegex(ValueError,"event ID"):
                replay.routes(path,markers,{0xFCE0CF:0xB4C,0xFCE133:0x8DF})
            for bad in ("8628 FCE124\n","9104 7ED56E\n","8162 FCE0CF\n8628 FCE124\n9104 7ED56E\n"):
                stock.write_text(bad)
                with self.assertRaisesRegex(ValueError,"glyph path"):
                    replay.routes(path,markers,0xB4C)


class Trials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom,cls.images,cls.trials,cls.report = replay.build()

    def test_all_after_call_trials(self):
        pins = json.loads((r.TEST/"returns.json").read_text())["images"]
        self.assertEqual({f"{n:03X}":t["sha256"] for n,t in self.trials.items()},pins)
        self.assertEqual(len(self.trials),14)
        for n,info in self.trials.items():
            event = self.report["events"][f"{n:03X}"]
            items = [p for p in event["passages"] if "payload" in p]
            self.assertTrue(all(p.get("after_call",False)==(n!=0xAF3) for p in items))
            moved,markers = replay.mapping(self.rom,n,items,info)
            self.assertEqual(len(info["ranges"]),len(items))
            for item,(start,end) in zip(items,info["ranges"]):
                self.assertEqual(start,moved[relocation.BUS+int(item["offset"],16)])
                self.assertEqual(end,moved[relocation.BUS+int(item["stop"],16)])
                self.assertIn(start+1,markers)
            self.assertTrue(all(any(a<pc<=b for a,b in info["ranges"]) for pc in markers))

    def test_robin_table_immediately_after_script(self):
        info = self.trials[0x631]
        offset = int(info["end"],16)-relocation.BUS
        self.assertEqual(self.images[0x631][offset:offset+8],bytes.fromhex("CF E0 E8 E0 33 E1 6E E1"))
        self.assertEqual(self.rom[offset:offset+8],b"\xff"*8)
