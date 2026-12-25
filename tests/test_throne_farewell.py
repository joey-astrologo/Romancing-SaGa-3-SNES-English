"""Guard the three callers of the shared Lance and Monika exchange."""
import json
import unittest

from tools import throne_farewell as f


class ThroneFarewell(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if f.SOURCE.exists():
            cls.base=f.SOURCE.read_bytes()
        else:
            from tools import sycamore
            sisters=f.k.s
            cls.base=f.k.build(sisters.build(sisters.j.combined(sycamore.guarded(),earlier="B",julian="B")))
        cls.info=f.compile_event(cls.base)
        cls.trial=f.build(cls.base)

    def test_exact_words_and_live_commands(self):
        native=f.source()
        self.assertEqual(self.base[0x3cd683:0x3cd6e7],native)
        self.assertEqual(self.trial[0x3cd683:0x3cd6e7],native)
        self.assertEqual(self.trial[self.info["limit"]-10:self.info["limit"]],native[80:90])
        self.assertEqual(self.info["stops"],[0x555c27,0x555cb7,0x555ce3,0x555d0e])
        self.assertEqual([self.trial[pos] for pos in self.info["stops"]],[0x2c]*4)
        place,first,second=self.info["names"]
        self.assertEqual(self.trial[place-2:place],b"\x3b\x0e")
        self.assertEqual(self.trial[first-2:second],b"\x4a\x06"*2)
        self.assertEqual(self.trial[self.info["after"]],0x24)
        self.assertEqual(f.actions()[0],f.k.actions()[0])

    def test_reserved_bytes_and_dispatch(self):
        self.assertEqual(f.r.sha(self.trial),f.SHA)
        restored=bytearray(self.trial)
        for lo,hi in f.AREAS:
            self.assertNotEqual(restored[lo:hi],self.base[lo:hi])
            restored[lo:hi]=self.base[lo:hi]
        self.assertEqual(f.a.army.prev.inventory_heading.checksum(restored),self.base)
        for event,location in ((0xb69,(0x5c28,0x55,0x5d19)),(0xb6a,(0x5c00,0x55,0x5c28))):
            self.assertEqual(f.a.event_direct.SLOT.unpack_from(self.trial,f.TABLE+event*5),location)
        self.assertEqual(self.info["bits"][:265],f.k.s.f.bitmap(self.base))
        self.assertEqual(self.info["bits"],f.k.s.f.bitmap(self.trial))
        self.assertEqual(len(self.info["bits"]),318)
        self.assertEqual(self.trial[0x536000:0x536070],self.base[0x536000:0x536070])
        self.assertEqual(self.trial[0x451000:0x451010],self.base[0x451000:0x451010])
        self.assertEqual(self.trial[0x555200:0x555b6f],self.base[0x555200:0x555b6f])
        self.assertEqual(self.trial[0x542300:0x542500],self.base[0x542300:0x542500])

    def test_damaged_fixtures(self):
        with self.assertRaisesRegex(ValueError,"Wrong Katarina parent"):
            f.build(self.trial)
        for addr in (f.TABLE+5*0xb69,f.TABLE+5*0xb6a,0x3cd696,0x3cd6c6,0x3cd6e6,0x541b80):
            damaged=bytearray(self.base)
            damaged[addr]^=1
            with self.assertRaises(ValueError):
                f.compile_event(damaged)
        damaged=bytearray(self.base)
        damaged[0x6a26f]^=1
        with self.assertRaisesRegex(ValueError,"keyboard loop"):
            f.custom(damaged)

    @unittest.skipUnless((f.ROOT/"evidence/results.json").exists(),"Requires private farewell replays")
    def test_controller_and_branch_pairs(self):
        root=f.ROOT/"evidence"
        report=f.verify(root,self.base,self.trial)
        self.assertEqual(json.loads((root/"results.json").read_text()),report)
        self.assertEqual((root/"index.html").read_text(),f.gallery(root,report))
        self.assertEqual(report["routing"],dict(slots=3072,prior=1662,current=318,samples=229379))
        run=report["controller"]
        self.assertEqual((run["boss"],run["field"],run["after"]),(6684,24851,720))
        self.assertEqual(run["ink"],[506,2715,3248,2424])
        self.assertEqual(run["trial"]["stops"],[[74810,75100],[75142,75300],[75311,75500],[75520,75700]])
        cases=report["branches"]
        self.assertEqual(cases["B60"]["ink"],[506,2209,2742,1918])
        self.assertEqual(cases["B60"]["ink"],cases["B60-nested"]["ink"])
        self.assertEqual(cases["B61"]["ink"],run["ink"])
        self.assertEqual(cases["B60-nested"]["trial"]["depth"],3)
        self.assertEqual(cases["B61"]["trial"]["depth"],2)
        self.assertEqual(len(report["edits"]),18)
        for label,case in report["edits"].items():
            self.assertEqual(len(case["timing"]["live"]),3 if len(label.split("-")[-1])<3 else 2)
        rows,_=f.read(root/"trial",f.SHA)
        rows[75127-51629][9]="0000000000000000"
        with self.assertRaisesRegex(ValueError,"Wrong live name"):
            f.dialogue(rows,info=self.info)
