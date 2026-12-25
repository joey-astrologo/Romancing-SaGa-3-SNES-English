"""Ensure the Dogwood timing work preserves the existing palace comparison."""
import json
import unittest

from tools import throne_timed as timing


@unittest.skipUnless((timing.ROOT/"results.json").exists(),"Needs private Dogwood recordings")
class TimedPalace(unittest.TestCase):
    def test_cold_and_assisted(self):
        report=timing.verify()
        self.assertEqual(report,json.loads((timing.ROOT/"results.json").read_text()))
        self.assertEqual(report["pictures"],99)
        self.assertEqual(report["boss"],6684)
        self.assertEqual(report["recordings"]["Katarina-trial"],dict(field=18940,pictures=15))
        self.assertEqual(report["recordings"]["trial"],dict(field=24851,pictures=54))
        self.assertEqual(len(report["recordings"]),7)
        with self.assertRaisesRegex(ValueError,"Wrong timed"):
            timing.verify(image=(timing.q.JOINED/"test.sfc").read_bytes())
