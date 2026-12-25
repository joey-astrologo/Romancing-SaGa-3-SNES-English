"""Katarina's first attempt to re-enter Loanne."""
import json
import unittest

from tools import loanne_gate as g


class LoanneGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=g.SOURCE.read_bytes()if g.SOURCE.exists()else g.q.combined()[1]
        cls.image=g.build(cls.base)
        cls.info=g.compile_event(cls.base)

    def test_original_and_steam(self):
        jp,en=g.source()
        self.assertEqual(en[50768][0],"I cannot return here yet!")
        self.assertEqual(self.base[0x3b347f:0x3b3496],jp[50768])
        self.assertEqual(self.image[0x3b33d3:0x3b34a9],self.base[0x3b33d3:0x3b34a9])
        self.assertEqual(self.info["events"],{0x496:(0x5363c0,0x536426)})
        self.assertEqual(self.image[g.START:g.START+11],self.base[0x3b3474:0x3b347f])
        self.assertEqual(self.image[0x536412:0x536426],self.base[0x3b3495:0x3b34a9])
        self.assertEqual(self.image[0x536412-30:0x536412],bytes.fromhex("4e0150")*10)
        self.assertEqual(g.a.event_direct.SLOT.unpack_from(self.image,g.SLOT),(0x63c0,0x53,0x6426))
        self.assertEqual(len(self.info["marks"]),9)
        self.assertEqual(g.p.x.markers(self.image),self.info["bits"])

    def test_storage(self):
        restored=bytearray(self.image)
        self.assertEqual(g.r.sha(restored),g.SHA)
        for lo,hi in g.AREAS:
            self.assertNotEqual(restored[lo:hi],self.base[lo:hi])
            restored[lo:hi]=self.base[lo:hi]
        self.assertEqual(g.a.army.prev.inventory_heading.checksum(restored),self.base)
        for addr in (0x5363bf,0x5363c0,0x5367ff,0x536800,0x1363c0,0x1367ff,0x540c78,0x540cff,
                     g.SLOT-10,g.SLOT,0x3b33eb,0x3b347f,0x3b34a8):
            bad=bytearray(self.base)
            bad[addr]^=1
            with self.assertRaises(ValueError):
                g.compile_event(bad)
        with self.assertRaisesRegex(ValueError,"Expected Dogwood"):
            g.build(self.image)

    @unittest.skipUnless((g.ROOT/"evidence/results.json").exists(),"Needs private gate recordings")
    def test_retained_evidence(self):
        root=g.ROOT/"evidence"
        report=g.verify(root,self.base,self.image)
        self.assertEqual(report,json.loads((root/"results.json").read_text()))
        self.assertEqual(g.gallery(root,report),(root/"index.html").read_text())
        self.assertEqual(report["controller"],dict(field=24851,boss=6684,pictures=54))
        self.assertEqual(report["routing"],dict(slots=3072,bank53=1832,bank55=391,samples=229379))
        k=report["katarina"]
        self.assertEqual(k["field"],18940)
        self.assertEqual(k["ink"],dict(ready=567,read=567,warning=567))
        self.assertEqual(k["party"],346)
        self.assertEqual(k["main"],dict(wait=[18804,18850],accepted=True,returned=18869))
        self.assertEqual([int(key)for key,value in k["edges"].items()if value["accepted"]],[18807,18850])
        left=g.read(root/"Katarina-control",g.PARENT,"Katarina")
        right=g.read(root/"Katarina-trial",g.SHA,"Katarina")
        for frame,col,value in ((18778,5,"FB3474"),(18788,5,"5363D9"),(18804,5,"53640F"),
                                (18850,14,"None"),(18869,3,"247"),(18871,11,"changed")):
            with self.subTest(frame=frame):
                row=right[frame]
                saved=row[col]
                row[col]=value
                with self.assertRaises(ValueError):
                    g.check_scene(left,right,self.info,18850)
                row[col]=saved

    @unittest.skipUnless((g.JOINED_ROOT/"results.json").exists(),"Needs private actor and gate pair")
    def test_joined(self):
        result=g.verify_joined()
        self.assertEqual(result["actor"]["pictures"],99)
        self.assertEqual(result["gate"]["routing"]["bank53"],1832)
        self.assertEqual(result["gate"]["controller"],dict(field=24851,pictures=54,boss=6684))
        self.assertEqual(result["gate"]["katarina"]["main"]["returned"],18869)
        base,image=g.joined()
        for lo,hi in g.AREAS:
            self.assertEqual(base[lo:hi],self.base[lo:hi])
            self.assertEqual(image[lo:hi],self.image[lo:hi])
        with self.assertRaises(ValueError):
            g.build(base)
