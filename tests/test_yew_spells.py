"""Probe measured spell dispatch and the last-pixel boundary without ROM edits."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil

from tools import yew_spells as s


class Geometry(unittest.TestCase):
    def test_tile_planes_and_lengths(self):
        data=bytearray(1024)
        data[0]=128
        data[-1]=1
        rows=s.pixels(data)
        self.assertEqual((rows[0][0],rows[-1][-1]),(1,2))
        self.assertEqual(s.delta(rows,s.pixels(bytes(1024))),{(0,0),(255,15)})
        with self.assertRaisesRegex(ValueError,"Missing tile"):
            s.pixels(data[:-1])

    def test_seven_cell_boundary(self):
        meta=dict(slot="D0",name="Lunar Light",bold=62,ink=60)
        speech=dict(paper=(120,249),old=(131,223),mark=232)
        obs=dict(cells=7,command=(31,126),speech=speech)
        self.assertEqual(s.classify(meta,obs)["group"],"Reuse")
        speech["old"]=(131,224)
        result=s.classify(meta,obs)
        self.assertEqual((result["group"],result["spill"]),("New strip",True))
        speech["old"]=(131,248)
        with self.assertRaisesRegex(ValueError,"edge"):
            s.classify(meta,obs)

    def test_source_and_route(self):
        with self.assertRaisesRegex(ValueError,"Yew"):
            s.names(b"")
        readers=["FFE61B","5B5086","5B5900"]
        s.route(dict(source="FD2E6E",name="Snooze"),dict(cells=3,readers=readers))
        with self.assertRaisesRegex(ValueError,"dispatch"):
            s.route(dict(source="FD2E6E",name="Snooze"),dict(cells=4,readers=readers))


@unittest.skipUnless((s.ROOT/"assisted/d3/sha256.txt").is_file(),"requires private Yew spell probes")
class Measurements(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=s.audit()
        cls.rows={row["slot"]:row for row in cls.report["rows"]}

    def test_all_schools(self):
        self.assertEqual(len(self.rows),42)
        self.assertEqual(self.report["original"],dict(cast=20,victory=11,timeout=11))
        self.assertEqual(self.report["groups"],{"English":5,"Widen":6,"Short gate":2,"Reuse":6,"New strip":23})
        self.assertTrue(all(v["field"]==160 and v["assisted"]["result"]=="cast" for v in self.rows.values()))
        self.assertEqual([v["name"] for v in self.rows.values() if v["group"]=="Reuse"],
                         ["Feather Seal","Tremor","Stoneskin","Hasten Time","Shadow Bolt","Lunar Light"])
        self.assertEqual([v["slot"] for v in self.rows.values() if v["spill"]],["AD","BD","C7","CF"])
        self.assertEqual([v["name"] for v in self.rows.values() if v["group"]=="Short gate"],["Snooze","Corona"])
        self.assertEqual([v["minimum_cells"] for v in self.rows.values() if v["group"]=="Widen"],[7,5,5,4,5,5])

    def test_live_dispatch(self):
        routes=[v["assisted"]["readers"] for v in self.rows.values()]
        self.assertEqual([sum(site in route for route in routes) for site in ("5B5800","5B5900","5B53E0")],
                         [36,41,10])
        self.assertEqual(self.rows["C0"]["assisted"]["cells"],5)
        self.assertEqual(self.rows["C0"]["glyphs"],4)
        self.assertEqual([self.rows["C5"][kind]["speech"]["mp"] for kind in ("original","assisted")],[6,99])
        self.assertEqual(sum(v["original"]["dim"] and v["original"]["edge"]>0 for v in self.rows.values()),9)

    def test_missing_punctuation_rejected(self):
        with TemporaryDirectory() as tmp:
            d=Path(tmp)
            for name in ("C2380F","C23817","C2CC1A","C2CC1E","C2CC37"):
                key=("C2CC1E" if name=="C2CC37" else name)+".bin"
                shutil.copyfile(s.ROOT/"assisted/aa"/key,d/(name+".bin"))
            with self.assertRaisesRegex(ValueError,"exclamation"):
                s.stage(d,True)


if __name__=="__main__":
    unittest.main()
