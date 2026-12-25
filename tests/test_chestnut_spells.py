"""Independent spell and actor coverage with the Beech evidence as control."""
from itertools import chain
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
from tools import chestnut_spells as m


class ChestnutSpells(TestCase):
    def test_route_inventory(self):
        paths=list(m.MATRIX.paths())
        self.assertEqual(len(paths),116)
        routes={p or "ordinary"for _,_,p in paths}
        self.assertEqual(len(routes),116)
        self.assertEqual({k for _,k,_ in paths},set(range(0xaa,0xd4)))
        self.assertFalse(routes&set(m.EXTRA))
        self.assertEqual(set(m.EXTRA),set(m.titles.m.CASES))
        self.assertEqual({k for k,_ in m.jobs()},routes|set(m.EXTRA))
        self.assertEqual(len(list(m.jobs())),121)
        self.assertEqual(sum(driver=="magnolia_center.lua"for _,driver in m.jobs()),38)
        self.assertEqual({x[0]for x in m.EXTRA.values()},{"Thomas","Sarah","Julian"})

    def test_timing(self):
        with TemporaryDirectory()as d:
            left,right=Path(d)/"left",Path(d)/"right"
            event="930 002100 0F 225 224 0\n"
            left.write_text(event)
            right.write_text(event.replace("224","205"))
            self.assertEqual(m.blanking(left,right),(1,[[0,930,224,205]]))
            for bad in (event.replace("930","931"),event.replace("002100","802100"),
                        event.replace("0F","80"),event.replace("225","226"),
                        event.replace("224","1364"),event.replace(" 0\n"," 1\n"),event*2):
                with self.assertRaises(ValueError):
                    right.write_text(bad)
                    m.blanking(left,right)
            for line in ("224","262"):
                left.write_text(event.replace("225",line))
                right.write_text(event.replace("225",line).replace(" 224 0"," 221 0"))
                with self.assertRaises(ValueError):
                    m.blanking(left,right)

    def test_wrong_image(self):
        with TemporaryDirectory()as d:
            with self.assertRaisesRegex(ValueError,"Wrong image"):
                m.capture(Path(d)/"record",bytes(10))
            self.assertFalse((Path(d)/"record").exists())

    @skipUnless((m.ROOT/"results.json").exists(),"requires the rejected variant")
    def test_prior_state_failure(self):
        # Identical spell results did not detect the separate Khalid route
        # failure. Keep this outcome distinct from the corrected candidate.
        data=m.verify(m.ROOT,candidate=m.SHA)
        self.assertEqual(data["summary"]["shifts"],602)
        self.assertNotEqual(m.SHA,m.panels.GUARDED)
        with self.assertRaisesRegex(ValueError,"Wrong spell image"):
            m.verify(m.ROOT)

    @skipUnless((m.FINAL/"results.json").exists(),"requires the guarded spell matrix")
    def test_complete_recordings(self):
        report=m.verify()
        summary=report["summary"]
        self.assertEqual(report["trial"],m.panels.GUARDED)
        self.assertEqual(report["parent"],m.PARENT)
        self.assertEqual(summary["frames"]+summary["extra_frames"],140260)
        self.assertEqual(summary["files"],1663)
        self.assertEqual(summary["video"],2854)
        self.assertEqual(summary["writes"],125830)
        self.assertEqual((summary["shifted"],summary["shifts"],summary["max_shift"]),(19,533,24))
        self.assertEqual((summary["count"],summary["casts"],summary["distinct"],summary["slots"]),
                         (116,57,42,5))
        self.assertEqual(sum(row["cast"]for row in report["extra"]),5)
        self.assertEqual(next(q["margins"]for q in report["extra"]if q["actor"]=="Julian"),[36,31])
        for row in chain(report["cases"],report["extra"]):
            if row["cast"]:
                l,r=row["margins"]
                self.assertLess(abs(l-r),10)
                if int(row["slot"],16)in m.titles.LABELS:
                    self.assertIn(r-l,(0,1))
