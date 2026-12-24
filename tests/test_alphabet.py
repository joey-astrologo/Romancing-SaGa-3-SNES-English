"""Regression checks for the expanded Bold trials and the Mode 5 name preview."""
import json
import unittest

from tools import alphabet_check as a, batch, cartridge, regression as r


class Alphabet(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.builds,cls.names = a.build()

    def test_trial_images_and_tables(self):
        pins = json.loads((r.TEST/"alphabet.json").read_text())
        self.assertEqual(set(self.builds),set(pins))
        for key,(image,info) in self.builds.items():
            self.assertEqual(r.sha(image),pins[key]["image"])
            if key=="japanese":
                self.assertEqual(image,r.rom_bytes())
                continue
            self.assertEqual(info["stock_ranges"],3072)
            self.assertTrue(image.startswith(batch.WIDTHS,cartridge.WIDTHS))
            self.assertTrue(image.startswith(batch.MASKS,cartridge.TRIAL_MASKS))

    def test_samples_have_all_glyphs_on_the_cartridge(self):
        seen = set()
        for key in a.SAMPLES:
            image,info = self.builds[key]
            start,end = (int(info[k],16)-0xC00000 for k in ("start","end"))
            seen.update(code-128 for code in image[start:end] if code>=128)
        self.assertEqual(seen,set(range(len(batch.FONT))))

    def test_wide_speech_uses_the_automatic_wrap(self):
        image,info = self.builds["english"]
        self.assertEqual([batch.width(line) for line in a.Masquerade.LINES],[166,222,142])
        rows = [bytes.fromhex(batch.pack(line,14)["encoded"]) for line in a.Masquerade.LINES]
        content = rows[0]+b"\x24"+rows[1]+rows[2]+b"\x4e\x01\x50"*2
        source = self.builds["japanese"][0]
        expected = source[a.Masquerade.START:0x3CB3BE]+content+source[0x3CB3EA:a.Masquerade.END]
        self.assertEqual(image[0x3CE060:int(info["end"],16)-0xC00000],expected)

    def test_company_preview_contains_only_aligned_names(self):
        html = a.company_preview(self.names)
        self.assertEqual(html.count('<figure data-key='),159)
        self.assertEqual(html.count('viewBox="0 0 128 16"'),159)
        self.assertIn("Louv Ore &amp; Mining",html)
        self.assertIn("105 Messana-Bent Farms",html)
        self.assertIn("110 / 128 px",html)
