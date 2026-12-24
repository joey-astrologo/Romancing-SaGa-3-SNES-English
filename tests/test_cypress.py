"""Cypress integration checks on the private emulator fixtures."""
import unittest

from tools import cypress as c


class Cypress(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shared=c.shared(c.join.elm.ROM.read_bytes())
        cls.image=c.isolate(cls.shared)
        cls.panels=c.ROOT/"panels"

    def test_cartridge(self):
        self.assertEqual(c.r.sha(self.image),c.SHA)
        self.assertEqual(self.image,(self.panels/"test.sfc").read_bytes())
        for p in (0xffdc,0x40ffdc):
            value=sum(self.image)&0xffff
            self.assertEqual(self.image[p:p+4],(value^65535).to_bytes(2,"little")+value.to_bytes(2,"little"))
        with self.assertRaises(ValueError):
            c.isolate(self.image)

    def test_item_branches(self):
        old=c.join.skills.CART.read_bytes()
        self.assertEqual(self.image[0x2cc3e:0x2cca5],old[0x2cc3e:0x2cca5])
        self.assertEqual(self.image[0x5e6003:0x5e603e],self.shared[0x2cc41:0x2cc7c])
        self.assertEqual(self.image[0x5e603e:0x5e6042],bytes.fromhex("5c7cccc2"))
        self.assertEqual(self.image[0x5e6000:0x5e6003],bytes.fromhex("f4f4cb"))
        self.assertEqual(self.image[0x5e6105:0x5e610c],bytes.fromhex("a301 c940cc f008"))
        self.assertEqual(self.image[0x5e6110:0x5e6115],bytes.fromhex("5c7c06c2 68"))

    def test_combat_panels(self):
        result=c.verify_battles(self.panels,self.image)
        self.assertEqual(len(result),8)
        self.assertEqual(sum(len(r["panels"]) for r in result.values()),33)
        self.assertEqual(sum(r["frames"] for r in result.values()),31)
        self.assertEqual(sum(r["data_files"] for r in result.values()),988)

    def test_inventory(self):
        self.assertEqual(c.verify_inventory(self.panels,self.image),
                         dict(visit=24,counts=13,menu=60,field=9))

    def test_old_hooks_reproduce_failure(self):
        self.assertEqual(c.verify_failure(c.ROOT.parent/"camp",c.ROOT/"camp"),dict(julian=16602,khalid=14862))

    def test_forest_and_keyboard(self):
        result=c.verify_routes(c.ROOT,self.image)
        self.assertEqual(sum(v["samples"] for v in result["camp"].values()),40180)
        self.assertEqual(sum(v["inventory"]["grants"] for v in result["camp"].values()),22)
        self.assertEqual(result["empty"],440)
        self.assertEqual(set(result["fast"]),{"Julian","Katarina"})
