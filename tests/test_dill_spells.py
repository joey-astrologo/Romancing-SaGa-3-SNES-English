"""Verify the complete spell replay and pin the brightness comparisons."""
import json
from unittest import TestCase,skipUnless
from unittest.mock import patch

from tools import dill_spells as spells


class DillSpells(TestCase):
    def test_selection(self):
        self.assertEqual(len(set(path for path,_ in spells.matrix.jobs())),121)
        self.assertEqual(spells.BRIGHTNESS,spells.matrix.PHASES[spells.d.s.SHA])
        self.assertEqual(spells.BRIGHTNESS,spells.matrix.PHASES[spells.d.t.TUNED])

    @skipUnless((spells.FOLDER/"results.json").exists(),"requires private Dill matrix")
    def test_combined(self):
        report=spells.verify()
        self.assertEqual(report["margins"],dict(centered=14,preserved=28))
        self.assertEqual(report["spells"],dict(count=116,casts=57,distinct=42,slots=5,centered=38,
             files=1663,video=2854,frames=128510,extra_frames=11750,writes=125830,shifted=30,
             shifts=415,max_shift=34))
        evidence=json.loads((spells.FOLDER/"results.json").read_text())
        self.assertEqual(evidence["summary"],report["spells"])
        self.assertEqual(evidence["brightness"],spells.BRIGHTNESS)
        self.assertEqual(evidence["trial"],spells.d.SHA)
        self.assertEqual(len(evidence["cases"])+len(evidence["extra"]),121)
        gallery=(spells.FOLDER/"index.html").read_text()
        self.assertIn("Dill",gallery)
        self.assertEqual(gallery.count("<article"),47)

    @skipUnless((spells.FOLDER/"results.json").exists(),"requires private Dill matrix")
    def test_drift(self):
        records=spells.lights(spells.FOLDER)
        self.assertEqual(len(records),80)
        altered=dict(records)
        altered[next(iter(records))]+=b"\n"
        with patch.object(spells,"lights",side_effect=[altered,records,records]):
            with self.assertRaisesRegex(ValueError,"brightness"):
                spells.unchanged(spells.FOLDER)
