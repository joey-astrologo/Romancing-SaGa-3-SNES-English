"""Prove the combined dispatch and retain the failed Dust comparison."""
import unittest
from tools import ash_items as item


class Combat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base,cls.image,cls.edits=item.builds()
        cls.report=item.verify(item.ROOT,cls.base,cls.image,cls.edits)

    def test_dispatch(self):
        self.assertEqual(item.r.sha(self.image),item.SHA)
        self.assertEqual(self.image[0x5d41ce:0x5d41de],bytes.fromhex("c9b802 f005 c9b002 d0ee 68 28 5c205efa"))
        self.assertEqual(self.image[0x5d4199:0x5d419d],bytes.fromhex("902b d031"))
        self.assertEqual(self.image[0x5d41c6:0x5d41ce],bytes.fromhex("c220 68 28 5c60085d"))
        self.assertEqual(self.image[0x5d41de:0x5d4200],self.image[0x1d41de:0x1d4200])
        with self.assertRaises(ValueError):
            item.direct(self.image)

    def test_rebuild_parents(self):
        earlier=(item.ROOT.parent/"spells/test.sfc").read_bytes()
        self.assertEqual(item.r.sha(earlier),item.REJECTED)
        pc,code=item.direct(earlier)
        direct=bytearray(earlier)
        direct[pc:pc+len(code)]=code
        self.assertEqual(item.ash.pine.join.banner.checksum(direct),self.image)
        changed=bytearray(earlier)
        changed[0x5d41cc]^=1
        with self.assertRaises(ValueError):
            item.direct(changed)

    def test_failed_return(self):
        f=item.forest
        old=f.record(f.CONTROL/"6",f.forest.BASE,6)
        new=f.record(item.ROOT.parent/"spells/forest/6",item.REJECTED,6)
        with self.assertRaisesRegex(ValueError,"Changed first fight"):
            f.compare(old,new,6)
        pos=(13652-f.forest.FIRST)*f.S+f.MAP+1
        self.assertEqual((old[pos],new[pos]),(5,4))
        self.assertEqual(self.report["forest"]["items"][6]["next_delta"],0)

    def test_replays(self):
        report=self.report
        self.assertEqual(len(report["items"]),8)
        self.assertEqual(sum(row["data_files"]for row in report["items"].values()),988)
        self.assertEqual(sum(len(row["panels"])for row in report["items"].values()),33)
        self.assertEqual(sum(row["samples"]for row in report["opening"].values()),40180)
        self.assertEqual(report["army"]["battle_frames"],18347)
        self.assertEqual(report["bosses"],{"A16":3,"6E6":4})
        self.assertEqual(report["spells"]["battle_frames"],5600)
        self.assertEqual([x["return_delta"]for x in report["forest"]["items"]],[0]*8)
