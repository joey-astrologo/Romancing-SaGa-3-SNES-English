"""Separate assisted study of the shared 494 conversation."""
import json
import unittest

from tools import loanne_party as m


class LoanneParty(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if m.SOURCE.exists():
            cls.base=m.SOURCE.read_bytes()
        else:
            cls.base=m.gate.build(m.gate.q.combined()[1])
        cls.info=m.compile_event(cls.base)
        cls.image=m.build(cls.base)

    def test_choices_and_storage(self):
        self.assertEqual(m.r.sha(self.image),m.SHA)
        self.assertEqual(self.info["events"],{0x494:(0x536430,0x536547)})
        self.assertEqual(self.info["stop"],0x5364d2)
        self.assertEqual(self.info["menu"],0x536527)
        self.assertEqual(self.image[m.START:m.START+56],self.base[0x3b33d3:0x3b340b])
        self.assertEqual(self.image[0x5364d2:0x5364d6],bytes.fromhex("2c282526"))
        self.assertEqual(self.image[0x536527:0x536547],self.base[0x3b3440:0x3b3460])
        self.assertEqual(self.image[0x5364ff],0x26)
        self.assertEqual(len(self.info["marks"]),33)
        self.assertEqual(m.p.x.markers(self.image),self.info["bits"])
        restored=bytearray(self.image)
        for lo,hi in m.AREAS:
            restored[lo:hi]=self.base[lo:hi]
        self.assertEqual(m.a.army.prev.inventory_heading.checksum(restored),self.base)
        for offset in (m.SLOT,m.SLOT+5,m.SLOT+10,m.START,0x136430,0x5367ff,0x540c86,0x3b33eb,0x3b3443):
            bad=bytearray(self.base)
            bad[offset]^=1
            with self.assertRaises(ValueError):
                m.compile_event(bad)

    @unittest.skipUnless((m.ROOT/"results.json").exists(),"Needs private assisted Loanne replays")
    def test_choices_and_bypass(self):
        report=m.verify()
        self.assertEqual(report,json.loads((m.ROOT/"results.json").read_text()))
        self.assertEqual(m.gallery(m.ROOT,report),(m.ROOT/"index.html").read_text())
        self.assertEqual(report["routing"],dict(slots=3072,bank53=1865,bank55=391,samples=229379))
        rows=report["records"]
        self.assertEqual(rows["Katarina"],dict(field=18940,next="496",frame=18778,role=12))
        self.assertEqual(rows["absent"]["next"],"inactive")
        self.assertEqual(rows["first"]["next"],rows["ten"]["next"])
        self.assertEqual(rows["second"]["next"],"43D")
        self.assertEqual(rows["reverse"]["next"],"495")
        self.assertEqual(rows["second"]["ink"]["selected"],[1051,467])
        self.assertEqual(rows["reverse"]["ink"]["selected"],[1051,584])
        self.assertEqual(rows["first"]["ink"]["talk"],[1021,0])
        left=m.read(m.ROOT/"second-control",m.PARENT,"second")
        right=m.read(m.ROOT/"second-trial",m.SHA,"second")
        with self.assertRaises(ValueError):
            m.scene(left,right,"first",self.info)
