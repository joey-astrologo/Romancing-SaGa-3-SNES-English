import json
from pathlib import Path
import tempfile
import unittest

from PIL import Image

from tools import core_boot, savegame as saves


class SaveTests(unittest.TestCase):
    def test_matrix(self):
        cases = list(saves.loads())
        self.assertEqual(len(cases), 18)
        for writer in saves.CORES:
            for reader in saves.CORES:
                self.assertIn((reader, writer, "japanese", "english"), cases)
            for source in saves.LANGUAGES:
                for target in saves.LANGUAGES:
                    self.assertIn((writer, writer, source, target), cases)

    def test_controller_only(self):
        key = core_boot.button
        self.assertTrue(all(key(f, "save") == key(f, "prepare") for f in range(9300)))
        self.assertEqual([key(f, "save") for f in (9470, 9600, 9650, 9770)], [2, 4, 8, 8])
        self.assertEqual([f for f in range(9300, 9981) if key(f, "save") == 8],
                         list(range(9650, 9654)) + list(range(9770, 9774)))
        self.assertEqual([key(f, "load") for f in (120, 330, 720, 810, 1500, 1680)],
                         [3, 8, 5, 8, 4, 8])

    def test_sram_write_timing_and_integrity(self):
        data = b"test" + saves.BLANK[4:]
        allowed = [saves.digest(data)]
        samples = {"9740": saves.digest(saves.BLANK), "9850": allowed[0]}
        saves.verify_bytes(saves.BLANK, data, "save", allowed, samples)
        saves.verify_bytes(data, data, "load", allowed)
        for before, after, mode in ((data, data, "save"), (saves.BLANK, saves.BLANK, "save"),
                                    (data, data[:-1], "load"), (data, saves.BLANK, "load"),
                                    (saves.BLANK, saves.BLANK, "load")):
            with self.assertRaises(ValueError):
                saves.verify_bytes(before, after, mode, allowed)
        with self.assertRaisesRegex(ValueError, "outside"):
            saves.verify_bytes(saves.BLANK, data, "save", allowed, {**samples, "9740": allowed[0]})

    def test_state_drift(self):
        state = dict(event="401", pc="FA58D5", active=0, row=1, count=2, story=2, hero=7,
                     actor=12, hp=145, name="8791a99650505050")
        worker = dict(route="save", frames=9980, captures=saves.WRITE,
                      state={"9415": state, "9850": state})
        saves.verify_state(worker, "snes9x", "english", "save")
        for field in state:
            worker["state"]["9850"] = {**state, field: None}
            with self.assertRaisesRegex(ValueError, "9850"):
                saves.verify_state(worker, "snes9x", "english", "save")
        worker["state"] = {}
        with self.assertRaisesRegex(ValueError, "samples"):
            saves.verify_state(worker, "snes9x", "english", "save")

    def test_screen_pins_and_restore(self):
        refs = json.loads((Path(__file__).parent/"mesen/savegame.json").read_text())
        self.assertEqual(set(refs), set(saves.CORES))
        for core, pins in refs.items():
            self.assertEqual(pins["save"]["before"], pins["load"]["restored"])
            self.assertEqual(set(pins["save"]), {*saves.WRITE.values(), "sram"})
            for digest in pins["save"]["sram"]:
                self.assertRegex(digest, r"^[a-f0-9]{64}$")
            for field in ("prompt", "options"):
                self.assertEqual(len({pins["load"][field+"-"+suffix] for suffix in ("j","e","b")}), 3)

    def test_wrong_language_or_changed_pixel_fails(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            image = Image.new("RGB", (256, 224))
            image.save(root/"options.png")
            refs = {"options-j": "256x224 "+saves.digest(image.tobytes()), "options-e": "other",
                    "options-b": "bold"}
            def verify(lang):
                return saves.verify_screens(root, {"1755": "options"}, refs, lang)
            self.assertEqual(verify("japanese"), 1)
            with self.assertRaisesRegex(ValueError, "options"):
                verify("english")
            with self.assertRaisesRegex(ValueError, "options"):
                verify("bold")
            image.putpixel((255, 223), (0, 0, 1))
            image.save(root/"options.png")
            with self.assertRaisesRegex(ValueError, "options"):
                verify("japanese")
