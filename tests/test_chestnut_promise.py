"""Verify the sibling build, then check outcomes independently of the B67 pair."""
import json
import unittest

from tools import chestnut_promise as cp


@unittest.skipUnless((cp.ROOT/"results.json").exists(),"Requires private Chestnut replays")
class ChestnutPromise(unittest.TestCase):
    def test_isolated_overlay(self):
        left,right=cp.images()
        self.assertEqual((cp.PARENT,cp.SHA),(cp.r.sha(left),cp.r.sha(right)))
        self.assertEqual(cp.comparison(right,cp.SHA),(left,right))
        broken=bytearray(right)
        broken[cp.p.START]^=1
        with self.assertRaisesRegex(ValueError,"Unpinned"):
            cp.comparison(broken,cp.SHA)
        with self.assertRaises(ValueError):
            cp.comparison(broken,cp.r.sha(broken))

    def test_combined_movie(self):
        result=cp.verify()
        self.assertEqual(result,json.loads((cp.ROOT/"results.json").read_text()))
        self.assertEqual(cp.p.gallery(cp.ROOT,result),(cp.ROOT/"index.html").read_text())
        self.assertEqual(result["controller"],dict(field=24851,boss=6684,pictures=54))
        self.assertEqual(result["katarina"]["trial"]["first"],17084)
        self.assertEqual(result["katarina"]["trial"]["next"],17230)
        self.assertEqual(len(result["edits"]),12)
        self.assertEqual(len(result["branches"]),3)

    @unittest.skipUnless((cp.GUARD/"results.json").exists(),"Requires action guard replays")
    def test_guarded_campaign(self):
        report=cp.verify(cp.GUARD,candidate=cp.GUARDED)
        self.assertEqual(report,json.loads((cp.GUARD/"results.json").read_text()))
        self.assertEqual(cp.p.gallery(cp.GUARD,report),(cp.GUARD/"index.html").read_text())
        self.assertEqual(cp.campaign(),dict(field=24851,boss=6684,pictures=54,katarina=18070))

    @unittest.skipUnless((cp.ROOT.parent/"low2/results.json").exists(),"Requires early guard regression")
    def test_reject_changed_street(self):
        early="b360c603343652550dd79469c043e7b7294fbffcb8602d909d33835c8e054d6f"
        with self.assertRaisesRegex(ValueError,"Changed field or party at 54583"):
            cp.campaign(cp.ROOT.parent/"low2",candidate=early)
