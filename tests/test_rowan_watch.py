"""Positive reads and exclusion of unexpected accesses in Rowan's ED, EF and E1 gaps."""
from pathlib import Path
import tempfile
import unittest

from tools import rowan_watch as watch


class RowanWatch(unittest.TestCase):
    def test_regions_and_controls(self):
        self.assertEqual(sum(b-a for a,b in watch.EXTRA),1408)
        self.assertTrue(all(b<=c for (_,b),(c,_) in zip(watch.REGIONS,watch.REGIONS[1:])))
        room,forest = watch.expected()
        self.assertEqual((len(room),len(forest)),(592,1361))
        self.assertEqual(room[:-1],forest[:591])
        self.assertEqual(room[-1],(9385,0xFCF279))
        self.assertEqual(sum(p==0xFE39AD for _,p in forest),17)
        self.assertEqual(sum(t in (10424,12112) for t,_ in forest),194)
        self.assertEqual(sum(t>=13063 for t,_ in forest),559)
        for _,p in room+forest:
            self.assertTrue(any(a<=p-0xC00000<b for a,b in watch.REGIONS))
            self.assertFalse(any(a<=p-0xC00000<b for a,b in watch.EXTRA))

    def test_reject_omitted_or_extra_reads(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ranges = "".join(f"{a:06X} {b:06X}\n" for a,b in watch.REGIONS)
            (root/"ranges.tsv").write_text(ranges)
            (root/"sha256.txt").write_text(watch.brook_storage.HAZEL)
            (root/"initial.srm").write_bytes(watch.r.fills()["FF"])
            for hits in watch.expected():
                def record(rows):
                    (root/"access.tsv").write_text("".join(f"{t} {p:06X}\n" for t,p in rows))
                    watch.check_log(root,hits)
                record(hits)
                for rows in (hits[:-1],hits[:2]+hits[3:],hits[::-1]):
                    with self.assertRaises(ValueError):
                        record(rows)
                for lo,hi in watch.EXTRA:
                    for p in (lo,hi-1):
                        with self.assertRaises(ValueError):
                            record([*hits,(9999,p+0xC00000)])
            (root/"ranges.tsv").write_text(ranges.split("\n",1)[1])
            with self.assertRaises(ValueError):
                record(hits)


if __name__=="__main__":
    unittest.main()
