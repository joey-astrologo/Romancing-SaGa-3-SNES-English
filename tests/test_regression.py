"""Check the test harness itself, including failure paths, without launching Mesen."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import regression as reg


class RegressionChecks(unittest.TestCase):
    def test_inventory_and_visual_references(self):
        refs = json.loads((reg.TEST/"japanese.json").read_text())
        self.assertEqual(set(refs), set(reg.ROUTES + reg.LIBRETRO + ("battle",)))
        self.assertEqual(len(reg.ROUTES), 8)
        for name in reg.ROUTES:
            screens = set(reg.SCREENS)
            if name == "julian":
                screens.update(["scene", *reg.DIALOGUE])
            self.assertEqual(set(refs[name]), screens)
        for name in reg.LIBRETRO:
            self.assertEqual(set(refs[name]), {"boot_0100", "boot_0400", "boot_1000"})
        for name in ("name", "profile"):
            self.assertEqual(len({refs[k][name] for k in reg.ROUTES}), 8)
        battle = refs.pop("battle")
        self.assertEqual(set(battle), {"miss","stun"})
        for key in battle.values():
            self.assertRegex(key, r"^[a-f0-9]{64}$")
        # Only Thomas's star screen has a second reviewed sprite pose.
        poses = refs["thomas"].pop("star")
        self.assertIsInstance(poses, list)
        self.assertEqual(len(poses), 2)
        self.assertEqual(len(set(poses)), 2)
        for pose in poses:
            self.assertRegex(pose, r"^512x448 [a-f0-9]{64}$")
            reg.compare({"star":pose}, {"star":poses})
        with self.assertRaises(ValueError):
            reg.compare({"star":"512x448 "+"0"*64}, {"star":poses})
        for group in refs.values():
            for value in group.values():
                self.assertRegex(value, r"^[1-9]\d*x[1-9]\d* [a-f0-9]{64}$")

    def test_missing_extra_or_changed_screens_fail(self):
        for actual in ({}, {"a": "y"}, {"a": "x", "b": "z"}):
            with self.assertRaises(ValueError):
                reg.compare(actual, {"a": "x"})
        with self.assertRaises(ValueError):
            reg.compare({}, {})

    def test_only_reviewed_animation_phases_pass(self):
        refs = json.loads((reg.TEST/"dialogue.json").read_text())
        for route, name in (("wait", "outcome"), ("door", "locked")):
            choices = refs[route][name]
            self.assertEqual(len(set(choices)), 2)
            for value in choices:
                self.assertRegex(value, r"^256x224 [a-f0-9]{64}$")
                reg.compare({name: value}, {name: choices})
            for invalid in (choices[0][:-1], "", "unexpected"):
                with self.assertRaises(ValueError):
                    reg.compare({name: invalid}, {name: choices})

    def test_nonblank_region_and_content(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"scene.png"
            frame = Image.new("RGB", (256, 224))
            frame.save(path)
            with self.assertRaisesRegex(ValueError, "Blank"):
                reg.screenshot(path)
            frame.putpixel((10, 10), (255, 255, 255))
            frame.save(path)
            whole = reg.screenshot(path)
            crop = reg.screenshot(path, (0,0,100,100))
            frame.putpixel((190, 190), (255, 255, 255))
            frame.save(path)
            self.assertNotEqual(whole, reg.screenshot(path))
            self.assertEqual(crop, reg.screenshot(path, (0,0,100,100)))

    def test_sram_patterns(self):
        seeds = reg.fills()
        self.assertEqual(seeds, reg.fills())
        self.assertEqual(set(seeds), {"00", "60", "FF", "random"})
        for key, data in seeds.items():
            self.assertEqual(len(data), 8192)
            if key != "random":
                self.assertEqual(set(data), {int(key, 16)})
            else:
                self.assertEqual(len(set(data)), 256)

    def test_trace_rejects_wrong_route_bad_pointer_or_early_exit(self):
        rows = [(0, "sram", "8192"), (10, "screen", "first"),
                (12, "event", "800 FC 0800 08EF"), (13, "event", "844 FC 118C 12E6"),
                (14, "done", "2")]
        bounds = [(0x800, 0, 0x3C0800, 0x3C08EF), (0x844, 0, 0x3C118C, 0x3C12E6)]
        with patch.object(reg.sfc, "event_ranges", return_value=bounds):
            reg.verify_trace(rows, 2, 14, b"", ["first"])
            for bad in (rows[1:], rows[:-1], rows[:3]+rows[-1:],
                        rows[:3]+[(13, "event", "844 FC 118D 12E6")]+rows[-1:]):
                with self.assertRaises(ValueError):
                    reg.verify_trace(bad, 2, 14, b"", ["first"])

    def test_name_argument_cannot_be_fetched_as_a_glyph(self):
        events = [(0, "sram", "8192"), (1, "event", "800 FC 0800 08EF"),
                  (2, "event", "846 FC 1399 1564"), (3, "fetch", "1509"),
                  (4, "fetch", "150B"), (5, "screen", "sample"), (6, "fetch", "150C"),
                  (7, "event", "848 FC 1836 1867"), (8, "done", "0")]
        bounds = [(0x800,0,0x3C0800,0x3C08EF), (0x846,0,0x3C1399,0x3C1564),
                  (0x848,0,0x3C1836,0x3C1867)]
        rom = bytes(0x3C1509) + bytes([0x4A, 2, 0x2C])
        with patch.object(reg.sfc, "event_ranges", return_value=bounds), \
             patch.object(reg, "DIALOGUE", {"sample": (1,0x3C1509,3,None)}):
            reg.verify_trace(events, 0, 8, rom, ["sample"])
            with self.assertRaisesRegex(ValueError, "Wrong text reads"):
                reg.verify_trace(events[:4]+[(4,"fetch","150A")]+events[4:],0,8,rom,["sample"])
