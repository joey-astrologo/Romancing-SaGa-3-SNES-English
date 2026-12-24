"""Khalid's spoken prompt and the shared battle choices."""
import unittest
from tools import army_orders as a


class ArmyOrders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path=a.r.WORK/"elm-tests/trial.sfc"
        if path.exists():
            source=path.read_bytes()
        else:
            from tools import elm_preview
            source=elm_preview.builds()[-1]
        cls.base=a.inventory_heading.combine(source,"Inventory")
        cls.info=a.compile_events(cls.base)
        cls.cart=a.build(cls.base)

    def test_steam(self):
        layout=a.layout()
        self.assertEqual([layout[k][0] for k in sorted(layout) if k>55000],
                         ["Commence Battle","Battle Prep","Sitrep","Standby"])
        self.assertEqual(layout[18759],["Orders, sir!"])
        self.assertEqual(layout[18795][0],"A goblin army advances on us this day.")
        self.assertEqual(len(layout[18795]),5)
        self.assertEqual(sum(a.source()[n].count("*pause") for n in layout),1)
        self.assertEqual(len(a.CALLERS),10)

    def test_isolation(self):
        self.assertEqual(a.r.sha(self.cart),a.SETTLED)
        self.assertEqual(a.r.sha(a.build(self.base,settle=False)),a.TRIAL)
        restored=bytearray(self.cart)
        for n,event in self.info.items():
            dest=a.TARGETS[n][2]
            slot=a.directory_trial.TABLE+a.event_direct.SLOT.size*n
            self.assertEqual(a.event_direct.SLOT.unpack_from(restored,slot),
                             (dest&65535,0x53,(dest&65535)+len(event["data"])))
            restored[slot:slot+5]=self.base[slot:slot+5]
            restored[dest:dest+len(event["data"])]=self.base[dest:dest+len(event["data"])]
            for pc in event["markers"]:
                i,b=divmod(pc-a.tavern.START,8)
                restored[a.tavern.BITMAP+i]^=1<<b
        self.assertEqual(a.inventory_heading.checksum(restored),self.base)

    def test_call_return(self):
        moved=self.info[0xaac]["moved"]
        self.assertEqual(moved[0x3ca5d8],0x532051)
        self.assertEqual(self.cart[0x53204f:0x53205f],self.base[0x3ca5d6:0x3ca5e6])
        self.assertEqual(self.cart[0x532464:0x532467],b"\x27\x2a\x2a")
        self.assertEqual(self.cart[0x53245e:0x532464],bytes.fromhex("4e01ff")*2)

    def test_candidate_requires_explicit_digest(self):
        candidate=bytearray(self.cart)
        candidate[-1]^=1
        digest=a.r.sha(candidate)
        self.assertTrue(a.translated(candidate,digest))
        self.assertFalse(a.translated(self.base))
        with self.assertRaises(ValueError):
            a.translated(candidate)
        with self.assertRaises(ValueError):
            a.translated(candidate,a.SETTLED)
        with self.assertRaises(ValueError):
            a.translated(self.base,a.PARENT)
        with self.assertRaises(ValueError):
            a.build(candidate)

    def test_reading_stop(self):
        a0,s0=a.controls("battle",False)
        a1,s1=a.controls("battle")
        self.assertEqual(len(a1),len(a0))
        self.assertEqual(sum(k!=v for k,v in zip(a0,a1)),4)
        self.assertEqual(set(s1.values())-set(s0.values()),{"second"})
        self.assertEqual(a.controls("prep",False),a.controls("prep"))

    @unittest.skipUnless((a.ROOT/"results.json").exists(),"Private route recordings required")
    def test_replays(self):
        report=a.verify(a.ROOT,self.base,self.cart)
        self.assertEqual(report["routing"],dict(slots=3072,samples=229379,added=77,earlier=1068))
        self.assertEqual(report["routes"]["battle"]["event"],"85B")
        self.assertEqual(a.verify_pair(a.ROOT,"prep",self.info,candidate=a.SETTLED)["event"],"AAD")
