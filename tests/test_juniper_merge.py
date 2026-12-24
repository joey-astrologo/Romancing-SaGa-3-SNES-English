"""Integration checks for the private Steam script trials."""
import json
import struct
import unittest

from tools import event_direct, juniper_merge as merge, rowan_build
from tools.regression import WORK, sha


ROOT=WORK/"juniper-integrated"
CAMP="10722072b6034268b85ad8af45ba79bf4921325f71db1a78a6f51ee4f192f634"
ALL="c13edf69c9ab33b56728cccc5913a4fdd517d232728829020f465acfe1512ad9"


class JoinedSteam(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=rowan_build.build()
        cls.full=merge.build(cls.parent,tavern=True,align=True)

    def test_slots_and_checksums(self):
        for digest,image in ((CAMP,merge.build(self.parent)),(ALL,self.full)):
            self.assertEqual(sha(image),digest)
            total=sum(image)&65535
            for header in (0xffdc,0x40ffdc):
                self.assertEqual(struct.unpack_from("<HH",image,header),(total^65535,total))
            for n,(a,b) in merge.SLOTS.items():
                if n!=0x84A or digest==ALL:
                    self.assertEqual(event_direct.SLOT.unpack_from(image,0x410000+n*5),(a,0x42,b))

    def test_rejects_collisions_and_unclaimed_changes(self):
        pc=0x425000
        edited=bytearray(self.full)
        edited[pc]^=1
        with self.assertRaisesRegex(ValueError,"Collision"):
            merge.overlay(edited,self.full,edited,[(pc,pc+1)])
        with self.assertRaisesRegex(ValueError,"Unexpected"):
            merge.overlay(bytearray(self.full),self.full,edited,[(pc+1,pc+2)])

    @unittest.skipUnless((ROOT/"routes.json").is_file(),"Needs private Snes9x replays")
    def test_six_routes(self):
        result=merge.verify(ROOT,self.parent,save=False)
        self.assertEqual(set(result),{CAMP,ALL})
        self.assertEqual(json.loads(json.dumps(result)),json.loads((ROOT/"routes.json").read_text()))

    @unittest.skipUnless((ROOT/ALL[:8]/"routing").is_dir(),"Needs private Mesen probes")
    def test_routing(self):
        report=merge.verify_routing(ROOT/ALL[:8]/"routing",self.parent,self.full)
        self.assertEqual(report,dict(sha256=ALL,slots=3072,probes=244226,marked=3150))
