"""Guard the experimental report and preserve evidence of its timing limits."""
import json
import unittest

from tools import army_sitrep as s


class ArmySitrep(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=s.SOURCE.read_bytes() if s.SOURCE.exists() else s.ash.rebuild(s.ash.pine.join.elm.builds())[0]
        cls.trial=s.build(cls.base)
        cls.info=s.script()

    def test_one_press_and_steam(self):
        self.assertEqual(s.army.layout()[62067],[
            ("Baron Godwin's vassals are","our foes this fine day."),
            ("The enemy has 4,000 men.","We also have 4,000 men.",
             "It may be a balanced fight, but","I know that we will secure victory!")])
        self.assertEqual(self.info["report_end"],0x533119)
        self.assertEqual(self.trial[0x533054:0x533057],bytes.fromhex("2b7824"))
        self.assertEqual(self.trial[0x533880:0x533886],bytes.fromhex("eaea5c7a1cc0"))
        self.assertEqual(s.r.sha(self.trial),s.AUTO)
        other=s.build(self.base,manual=True)
        self.assertEqual(s.r.sha(other),s.MANUAL)
        self.assertEqual(other[0x533054:0x533056],bytes.fromhex("2c24"))
        self.assertEqual(other[0x533055:0x533118],self.trial[0x533056:0x533119])

    def test_only_report_bytes(self):
        self.assertEqual(self.trial[0x3c327d:0x3c3286],self.base[0x3c327d:0x3c3286])
        self.assertEqual(self.trial[0x3c3286:0x3c3288],bytes.fromhex("4f5c"))
        bits={p for p in self.info["bits"] if p<s.army.SPEECH}
        self.assertEqual(len(bits),59)
        cart=bytearray(self.trial)
        for p in bits:
            i,b=divmod(p-0x530000,8)
            self.assertTrue(0x600<=i<0x680 and cart[0x540000+i]&(1<<b))
            cart[0x540000+i]^=1<<b
        for a,b in ((0x3c3286,0x3c3288),(0x533000,0x533119),(0x533800,0x533900)):
            cart[a:b]=self.base[a:b]
        self.assertEqual(s.army.prev.inventory_heading.checksum(cart),self.base)
        with self.assertRaises(ValueError):
            s.build(self.trial)

    @unittest.skipUnless((s.ROOT/"paired/results.json").exists(),"Private army recordings required")
    def test_cold_route_and_adverse_pulses(self):
        folder=s.ROOT/"paired"
        report=s.verify(folder,self.base,self.trial)
        self.assertEqual(report,json.loads((folder/"results.json").read_text()))
        self.assertEqual(s.gallery(folder),(folder/"index.html").read_text())
        self.assertEqual((report["guards"],report["markers"],report["samples"]),(816,1345,229379))
        self.assertEqual(report["natural"]["combat_video"],9901)
        self.assertEqual(report["natural"]["pixels"],[1139,2746])
        self.assertEqual(report["natural"]["frames"],49130)
        self.assertEqual(report["natural"]["transition"],[40379,40380,40381,40382,49960,49961,49962,49963,49964,49965])
        probes=report["assisted"]
        for t in ("0","39514"):
            self.assertIsNone(probes["trial"][t]["first_7f"])
        for t in ("39525","39526"):
            self.assertEqual(probes["trial"][t]["first_f30d"],42604)
        self.assertIsNone(probes["manual"]["39525"]["first_7f"])
        self.assertEqual(probes["manual"]["39526"]["first_f30d"],42636)
