"""Storage is measured separately from live access checks."""
from contextlib import closing
import sqlite3
import unittest

from tools import regression as r, storage


class Storage(unittest.TestCase):
    def test_split_at_exclusions_and_bank_edges(self):
        data = bytes(0xff00) + b"\xff"*512
        self.assertEqual(storage.runs(data),[(0xff00,0x10000),(0x10000,0x10100)])
        self.assertEqual(storage.runs(data,[(0xff80,0x10010)]),[(0x10010,0x10100),(0xff00,0xff80)])
        with self.assertRaises(ValueError):
            storage.runs(data,[(0,len(data)+1)])

    def test_directory_and_whole_events(self):
        row = (5,10,3,1,7,{"A"},21,True)
        second = (5,14,2,2,3,{"B"},21,True)
        result = storage.budget([row,second])
        self.assertEqual((result["events"],result["directory_bytes"],result["event_copies"]),(1,7,26))
        with self.assertRaisesRegex(ValueError,"Ambiguous"):
            storage.budget([row,(6,12,2,3,9,{"C"},21,False)])

    def test_exclusive_end_and_no_event_splitting(self):
        row = (5,10,3,1,7,{"A"},21,True)
        result = storage.placement([row],[(0,24),(0x10000-25,0x10000)],1)
        self.assertTrue(result["directory_fits"])
        self.assertEqual(result["unplaced_bytes"],25)
        self.assertEqual(storage.placement([row],[(0,46)],1)["unplaced"],0)

    def test_storage_sample(self):
        rom,layout,room = r.verify_db(r.rom_bytes())
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            study = r.opening_fit.measure(db,rom,layout)
            _,_,_,trial = r.combined.build(rom,layout,study,room,r.font.english(db),storage=True)
            report = storage.audit(db,rom,trial)
        self.assertEqual(report["opening_headroom"],2447)
        self.assertEqual(report["original_ff"][0],dict(start="2DC3C0",end="2E0000",size=15424))
        for gap in report["unverified_ff"]:
            a,b = int(gap["start"],16),int(gap["end"],16)
            self.assertTrue(b<=0x2DD000 or a>=0x2DF000)
            self.assertEqual(rom[a:b],b"\xff"*gap["size"])
        full = report["modeled"]
        self.assertEqual((full["passages"],full["events"],full["event_copies"]),(1098,593,102868))
        self.assertEqual((full["glyphs"],full["mask_bytes"],full["directory_bytes"]),(76,4864,4151))
        self.assertEqual([d["unplaced_bytes"] for d in report["simulations"]],[18065,0,0])
