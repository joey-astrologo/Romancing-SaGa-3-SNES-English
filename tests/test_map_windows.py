"""Guard the map entrances and paired dialogue measurements without Mesen."""
from pathlib import Path
import tempfile
import unittest

from tools import longer_check, map_windows as scenes, regression as r


class MapWindows(unittest.TestCase):
    def test_stock_entrances_and_callers(self):
        rom = r.rom_bytes()
        scenes.check_maps(rom)
        for pos in (0x380500+2*0x301,0x380D95,0x381E21,0x381FB4,0x38BA1D,
                    0x3B705C,0x3BEF1C,0x3C2D89,0x3C2E09):
            with self.subTest(pos=hex(pos)),self.assertRaises(ValueError):
                bad = bytearray(rom)
                bad[pos] ^= 1
                scenes.check_maps(bad)

    def test_four_previous_failures_and_neighbors(self):
        self.assertEqual(set(scenes.PRIORITY),longer_check.OFFSCREEN-{60185})
        self.assertTrue(set(scenes.PRIORITY)<=scenes.PAGES.keys())
        self.assertEqual(len(scenes.PAGES),14)
        self.assertEqual(set(scenes.ROUTES),set(scenes.CASES))
        for key,events in scenes.ROUTES.items():
            group = [p for p in scenes.PAGES.values() if p[0] in events]
            self.assertEqual({p[0] for p in group},set(events))
            self.assertEqual(len({p[5] for p in group}),len(group))
            for _,start,jp,en,close,_,_,_ in group:
                self.assertTrue(start<jp<=en<close-12<scenes.CASES[key][1])

    def test_wrong_arrival_or_story_flag(self):
        trace = """7861 flag 36 FC CC
7861 flag 80 02 A2
7862 jump F81E1E 025F
7956 arrival 021C 00B8 0100 FBEF16
8640 map 021C 00B8 0100 FBEFD3
9320 done 7
"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root/"trace.tsv"
            path.write_text(trace)
            self.assertEqual(scenes.check_trace(root,"722",0xFBEF16),{8640:(0x21C,0xFBEFD3)})
            for before,after in (("00B8","00B0"),("021C","021B"),("A2","A1"),("F81E1E","F81E19")):
                path.write_text(trace.replace(before,after))
                with self.assertRaises(ValueError):
                    scenes.check_trace(root,"722",0xFBEF16)

    def test_visible_ink_at_both_corners(self):
        data = bytearray(2+108*18)
        data[:2] = (10500).to_bytes(2,"little")
        data[4:6] = bytes([0xC0,0xA0])
        data[-2:] = bytes([1,1])
        screen = bytearray(256*224)
        screen[111*256+80] = screen[158*256+223] = 1
        item = dict(line=66873,width=9,height=3)
        def verify(left=80,tick=10500):
            return scenes.verify_text(data,screen,item,tick,left,111,False)
        self.assertEqual(verify(),2)
        for left,tick in ((113,10500),(81,10500),(80,10501)):
            with self.assertRaises(ValueError):
                verify(left,tick)
        screen[158*256+223] = 0
        with self.assertRaises(ValueError):
            verify()
