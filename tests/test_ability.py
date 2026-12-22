"""Test skill help mapping, effects and guards against partial verification."""
import json
from pathlib import Path
import tempfile
import unittest

from tools import ability, regression, sfc


class AbilityTests(unittest.TestCase):
    def test_hidden_cursor_and_wrong_row_are_distinct(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "remaining.png"
            screen = Image.new("RGB", (256, 224))
            screen.putpixel((40, 40), (222, 222, 222))
            screen.putpixel((40, 41), (24, 24, 24))
            screen.save(path)
            hidden = regression.screenshot(path)
            screen.putpixel((10, 55), (247, 247, 214))
            screen.save(path)
            self.assertEqual(hidden, regression.screenshot(path))
            screen.putpixel((10, 39), (247, 247, 214))
            screen.save(path)
            with self.assertRaisesRegex(ValueError, "cursor row"):
                regression.screenshot(path)

    def test_axe_rotation_keeps_shape_and_colors(self):
        class Sprite:
            def __init__(self, points):
                self.points = points

            def getpixel(self, xy):
                return self.points.get(xy, (0, 0, 0))

        # Synthetic 15 by 15 sprite with the same color counts.
        cells = [(x,y) for x in range(15) for y in range(15)]
        handle = [(x, 1) for x in range(1,14)] + [(1, y) for y in range(2,14)] + [(2,13), (13,13)]
        other = [xy for xy in cells if xy not in handle]
        shape = {xy: (173,99,33) for xy in handle}
        shape.update({xy: (247,247,214) if i < 50 else (49,49,49) for i,xy in enumerate(other[:106])})
        def pattern(points):
            return ability.axe_pattern(Sprite({(100+x,140+y): c for (x,y),c in points.items()}))
        original = pattern(shape)
        self.assertEqual(original, pattern({(14-y,x): c for (x,y),c in shape.items()}))
        shape[0,0] = (49,49,49)
        self.assertNotEqual(original, pattern(shape))
        del shape[0,0]
        with self.assertRaises(ValueError):
            pattern(shape)

    def test_lookup_handles_empty_and_shared_slots(self):
        rom = bytes(sfc.SKILL_LOOKUP) + bytes([255, 0, 184, 0]) + bytes([255])*252
        links = list(sfc.skill_help(rom))
        self.assertEqual(len(links), 256)
        self.assertEqual([slot for _, _, slot in links[:4]], [None, 0, 184, 0])
        self.assertEqual(links[56][1], 0x3E94FB)
        for bad in (rom[:-1], rom[:-1]+bytes([185])):
            with self.assertRaises(ValueError):
                list(sfc.skill_help(bad))

    def test_target_cost_and_single_hit_are_required(self):
        good = [(f, "combat", v) for f,v in ability.COMBAT.items()]
        ability.verify_combat(good)
        for field, wrong in enumerate(("00", "03", "80", "1F", "10", "53", "8")):
            bad = good.copy()
            parts = bad[6][2].split()
            parts[field] = wrong
            bad[6] = (11570, "combat", " ".join(parts))
            with self.subTest(field=field), self.assertRaises(ValueError):
                ability.verify_combat(bad)

    def test_menu_reads_reject_missing_or_corrupt_bytes(self):
        rom = bytes(0x400000)
        menu = [(16651, "skill", "38")]
        menu += [(16533, "load", f"{p:X} 00") for p in range(0xFD29F0, 0xFD29FB)]
        addresses = [0xFE94FB, *range(0xFD604E, 0xFD6052), 0xFD604E, 0xFD604F,
                     0xFD64E8, *range(0xFD64EA, 0xFD64F5), *range(0xFD64E8, 0xFD64FF)]
        menu += [(16651, "load", f"{p:X} 00") for p in addresses]
        ability.verify_reads(menu, rom)
        for bad in (menu[1:], menu[:12]+menu[13:], menu[:-2], menu+[(16651,"load","FD64E8 FF")]):
            with self.assertRaises(ValueError):
                ability.verify_reads(bad, rom)

    def test_screen_inventory(self):
        refs = json.loads((regression.TEST/"tomahawk.json").read_text())
        self.assertEqual(list(refs), list(ability.SHOTS.values()))
        self.assertEqual(len(set(refs.values())), 9)
        self.assertTrue(refs["technique"].startswith("218x64 "))
