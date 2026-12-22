"""Controller, state and full-frame checks for the English libretro replays."""
import unittest

from PIL import Image

from tools import core_boot as worker, core_room as room


class CoreRoomTests(unittest.TestCase):
    def test_input_schedule(self):
        wait = [worker.button(f, "wait") for f in range(9461)]
        prepare = [worker.button(f, "prepare") for f in range(9461)]
        self.assertTrue(all(worker.button(f, "") is None for f in range(1, 1001)))
        self.assertEqual([f for f in range(9461) if wait[f] != prepare[f]], list(range(9220, 9224)))
        self.assertEqual(prepare[9220:9224], [5] * 4)
        self.assertEqual([wait[f] for f in (120, 300, 330, 375, 405, 435, 540, 600)],
                         [3, 5, 8, 5, 5, 5, 8, 3])
        self.assertEqual(wait[7800:8300], [5]*24 + [6]*106 + [5]*170 + [6]*124 + [5]*76)
        self.assertEqual(wait[9000:9040], [4]*40)
        self.assertEqual(wait[9200:9271], [None]*70 + [8])

    def test_color_recovery(self):
        # One dark, one midrange and one light channel in each core's format.
        for core, rgb in (("mesen", (16, 132, 255)), ("bsnes", (5, 132, 255)),
                          ("bsnes2014_accuracy", (16, 132, 255)), ("snes9x", (16, 129, 255))):
            width = 512 if core == "bsnes2014_accuracy" else 256
            im = Image.new("RGB", (width, 224), rgb)
            self.assertEqual(room.pixels(im, core), bytes([2, 16, 31]) * (256*224))
        with self.assertRaisesRegex(ValueError, "color curve"):
            room.pixels(Image.new("RGB", (256, 224), (6, 0, 0)), "bsnes")

    def test_neither_duplicate_nor_edge_pixels_ignored(self):
        im = Image.new("RGB", (512, 224))
        core = "bsnes2014_accuracy"
        before = room.pixels(im, core)
        im.putpixel((511, 223), (0, 8, 0))
        with self.assertRaisesRegex(ValueError, "doubled columns"):
            room.pixels(im, core)
        im.putpixel((510, 223), (0, 8, 0))
        self.assertNotEqual(room.pixels(im, core), before)
        with self.assertRaisesRegex(ValueError, "dimensions"):
            room.pixels(im, "mesen")

    def test_state_and_capture_schedule(self):
        report = {"route": "prepare", "frames": 9460, "state": {},
                  "captures": {"9165": "prompt", "9255": "options", "9415": "outcome"}}
        room.verify(report, "bsnes", "prepare")
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            room.verify(report, "snes9x", "prepare")
        base = dict(event="401", pc="FA5842", active=1, row=0, count=0, story=1)
        menu = dict(base, pc="FA58D0", story=2, row=1, count=2)
        end = dict(menu, active=0, pc="FA58D5")
        report["state"] = {"4060": base, "9165": dict(base, pc="FA5881", story=2),
                           "9255": menu, "9276": end, "9415": end, "9460": end}
        room.verify(report, "snes9x", "prepare")
        for frame, key, value in (("9255", "row", 0), ("9276", "story", 3), ("9460", "active", 1)):
            bad = report["state"].copy()
            bad[frame] = {**bad[frame], key: value}
            with self.assertRaisesRegex(ValueError, frame):
                room.verify(dict(report, state=bad), "snes9x", "prepare")
        with self.assertRaisesRegex(ValueError, "schedule"):
            room.verify(report, "snes9x", "wait")

    def test_matrix_requires_all_pairs(self):
        cases = {}
        seeds = dict.fromkeys(("00", "FF", "60", "random"))
        for name in seeds:
            seeds[name] = name
        for core in room.CORES:
            for name in (*seeds, "wait", "prepare"):
                route = name not in seeds
                ref = ("mesen-english-" if route else core+"-") + name
                cases[ref] = dict(sram=seeds.get(name, "FF"), comparisons=3)
                cases[core+"-english-"+name] = dict(cases[ref], reference=ref, rom="trial",
                    state_checks=6 if route and core != "bsnes" else 0)
        result = room.verify_matrix(cases, "trial", seeds)
        self.assertEqual((len(result["boots"]), len(result["choices"])), (12, 6))
        for bad in ({"sram": "00"}, {"comparisons": 2}, {"rom": "original"}, {}):
            key = "bsnes-english-random"
            with self.assertRaisesRegex(ValueError, key):
                room.verify_matrix({**cases, key: {**cases[key], **bad} if bad else {}}, "trial", seeds)
