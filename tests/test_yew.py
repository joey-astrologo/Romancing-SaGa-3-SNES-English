"""Monitor recombination, the occupied banks and both transition boundaries."""
import unittest
import zlib
from tools import yew as y, yew_ellen as e


class Yew(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root=y.ROOT/'trial'
        cls.base,cls.image,cls.extra=y.images()

    def test_joins(self):
        self.assertEqual(y.r.sha(self.image),y.SHA)
        self.assertEqual(y.r.sha(self.base),y.BASE)
        self.assertEqual(self.image,(self.root/'test.sfc').read_bytes())
        self.assertEqual(len(self.image),8388608)
        with self.assertRaisesRegex(ValueError,"Collision"):
            y.join(self.image,self.base,y.digits.edits(y.digits.joined.CART.read_bytes()))
        with self.assertRaisesRegex(ValueError,"Collision"):
            y.join(self.base,self.base,[(1,b"xy"),(2,b"z")])
        with self.assertRaises(ValueError):
            y.stage(self.base)

    def test_observed_deltas_only(self):
        for name in e.RANGES:
            a,b=[d/"camp/ellen"/name for d,sha in e.CARTS.values()]
            left,right=[(p/"trace.tsv").read_bytes()for p in (a,b)]
            old,new=[zlib.decompress((p/"states.z").read_bytes())for p in (a,b)]
            e.compare(y.SHA,name,left,right,old,new)
            corrupt=bytearray(new)
            corrupt[-1]^=1
            with self.assertRaises(ValueError):
                e.compare(y.SHA,name,left,right,old,corrupt)
            with self.assertRaises(ValueError):
                e.compare(y.SHA,name,left,right[:-1],old,new)
            with self.assertRaises(ValueError):
                e.compare(y.ash.SHA,name,left,right,old,new)
        video=e.verify(e.ROOT)
        self.assertEqual(video['Luna']['different'],0)
        self.assertEqual(video['WWWWWWWW']['different'],72)

    def test_both_openings(self):
        routes=y.check_field(self.root,self.image)
        self.assertEqual(sum(r['samples']for r in routes.values()),40180)
        self.assertEqual(sum(r['inventory']['grants']for r in routes.values()),22)

    def test_party_and_forest(self):
        report=y.ash.check_routes(self.root,self.image,self.extra,candidate=y.SHA,battle_items=True,ellen=e.compare)
        self.assertEqual(report["camp"]["frames"],214590)
        self.assertEqual(report["army"]["battle_frames"],18347)
        self.assertEqual(report["forest"]["frames"],54517)
        self.assertEqual(report["forest"]["screen_pairs"],104)

    def test_gwayne(self):
        items=y.items.cypress.verify_battles(self.root,self.image,candidate=y.SHA)
        self.assertEqual(sum(row['data_files'] for row in items.values()),988)
