"""Same-button item comparisons and the independent Rev 1 timing control."""
import unittest
import zlib

from tools import item_forest as forest


class ForestItems(unittest.TestCase):
    def test_loadout(self):
        for item in range(8):
            edits=forest.setup(item)
            self.assertEqual(edits[:2],[(0xf047,bytes([item,8,9,255])),(0xf32a,bytes([item,2]))])
            self.assertEqual(edits[2:],[(0xf020,b"\x31")] if item>=5 else [])
            self.assertEqual(max(forest.frames(item,True,None)),forest.EVENTS[item][2]+2570)

    def test_japanese_delay(self):
        self.assertEqual(max(forest.frames(2,True,1)),17138)
        self.assertEqual([(t,forest.native_inputs(t,0),forest.native_inputs(t,1))
                          for t in range(1,17139) if forest.native_inputs(t,0)!=forest.native_inputs(t,1)],
                         [(15648,0,None),(15652,None,0)])
        with self.assertRaises(ValueError):
            forest.frames(5,True,1)

    def test_field_bounds(self):
        self.assertEqual(forest.SIZE,2776)
        empty=bytes(forest.STRIDE)
        self.assertEqual(forest.hp(empty,forest.FIRST),(0,0,0))
        for t,at in [(forest.FIRST-1,10),(forest.FIRST,forest.STRIDE),(forest.FIRST+1,0)]:
            with self.assertRaises(ValueError):
                forest.sample(empty,t,at,1)
        with self.assertRaisesRegex(ValueError,"Incomplete"):
            forest.check_route(empty,2,"trial")

    @unittest.skipUnless((forest.packet.ROOT/"test.sfc").exists() and forest.item_attack.p.weapon.CART.exists(),
                         "Needs private help and weapon images")
    def test_control(self):
        self.assertEqual(forest.r.sha(forest.control()),forest.BASE)

    @unittest.skipUnless((forest.ROOT/"native-bag/1/2/image.sha256").exists(),"Needs item forest recordings")
    def test_battle_and_followup(self):
        report=forest.verify()
        self.assertEqual(len(report),9)
        self.assertEqual(report["Faerie Stone"]["control"]["next"],14186)
        self.assertEqual(report["Supreme Balm"]["trial"]["hp"],(74,110))
        self.assertEqual(report["Supreme Balm"]["control"]["hp"],(74,88))
        self.assertEqual(report["Japanese B"]["1"]["next"],16278)
        self.assertEqual(report["Depetrifier"]["trial"]["return"],13485)
        self.assertEqual(sum(v["first_roaming_change"] is not None for v in report.values()),7)

    @unittest.skipUnless((forest.ROOT/"follow/trial/5/party.z").exists(),"Needs Faerie Stone recording")
    def test_reject_mutation(self):
        data=bytearray(zlib.decompress((forest.ROOT/"follow/trial/5/party.z").read_bytes()))
        for t,at,msg in [(11791,0x594,"Group damage"),(11747,0x847,"Battle equipment"),
                         (12700,0x47,"Field equipment"),(13440,0x32b,"Reserve stack"),
                         (14236,0x514,"next formation")]:
            pos=(t-forest.FIRST)*forest.STRIDE+at
            data[pos]^=1
            with self.assertRaisesRegex(ValueError,msg):
                forest.check_route(data,5,"trial")
            data[pos]^=1
