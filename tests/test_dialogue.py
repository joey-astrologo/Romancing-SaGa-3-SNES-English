"""Guard the scene checks independently from Mesen."""
import json
from pathlib import Path
import tempfile
import unittest

from tools import dialogue, regression, sfc


class DialogueChecks(unittest.TestCase):
    def test_highlight_retains_shape_and_row_while_pulsing(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "options.png"
            def capture(y, color):
                image = Image.new("RGB", (256, 224))
                image.putpixel((18, y), color)
                image.save(path)
                return regression.screenshot(path)
            first = capture(98, (255, 99, 99))
            self.assertEqual(first, capture(98, (255, 107, 107)))
            self.assertNotEqual(first, capture(114, (255, 99, 99)))
            with self.assertRaisesRegex(ValueError, "highlight"):
                capture(98, (255, 255, 255))

    def test_reviewed_screens_distinguish_choices_and_speakers(self):
        refs = json.loads((regression.TEST / "dialogue.json").read_text())
        self.assertEqual(set(refs), set(dialogue.CASES))
        for name, (_, _, screens) in dialogue.CASES.items():
            self.assertEqual(set(refs[name]), set(screens))
        self.assertEqual(refs["wait"]["prompt"], refs["prepare"]["prompt"])
        for field in ("options", "outcome"):
            self.assertNotEqual(refs["wait"][field], refs["prepare"][field])
        self.assertNotEqual(refs["fixed"]["spoken"], refs["renamed"]["spoken"])
        self.assertEqual(len({refs[name]["reply"] for name in dialogue.NPC}), 3)

    def test_auto_wrap_only_removes_the_observed_break(self):
        source = ["あ", "*newline", "い", "*newline", "う"]
        row = (63203, None, None, None, None, source)
        self.assertEqual(sfc.match_symbols(row), ("あ", "い", "*newline", "う"))
        self.assertEqual(sfc.match_symbols((63204, *row[1:])), tuple(source))
        self.assertEqual(source.count("*newline"), 2)
        with self.assertRaises(ValueError):
            sfc.match_symbols((*row[:5], source[:3]))

    def test_wrong_player_source_truncation_or_return_address_fails(self):
        rom = bytes(0x3C1509) + b"\x4a\x02"
        events = [0x800, 0x846, 0x848]
        name = "8CA88283848586AD"
        rows = [(0, "player", "02 " + name), (0, "source", "player"), (0, "expanded", name)]
        rows += [(0, "fetch", p) for p in ["FC1509", *[f"{p:X}" for p in range(0x7ED56D,0x7ED575)], "FC150B"]]
        dialogue.verify("renamed", rows, events, rom)
        for i, value in ((1,"table"), (2,name[:-2]), (-1,"FC150A")):
            bad = rows.copy()
            bad[i] = (0, rows[i][1], value)
            with self.assertRaises(ValueError):
                dialogue.verify("renamed", bad, events, rom)

    def test_misrouted_choice_and_npc_are_rejected(self):
        for label, tail in (("wait", [0x400, 0x401]), ("prepare", [0x400, 0x401, 0x40D]),
                            ("town", [0x716, 0x71B]), ("defeat", [0x716, 0x71B]),
                            ("victory", [0x716, 0x71C])):
            with self.subTest(label=label), self.assertRaisesRegex(ValueError, "Wrong"):
                dialogue.verify(label, [], dialogue.KATARINA + tail, b"")
