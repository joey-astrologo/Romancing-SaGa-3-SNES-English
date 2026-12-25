"""B59 after Mikhail's address, with the earlier Thomas continuation intact."""
import json
import unittest

from tools import throne_follow as f


class ThroneFollow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=f.SOURCE.read_bytes() if f.SOURCE.exists() else f.t.build(f.lp.build(f.lp.laurel.build()))
        cls.info=f.compile_event(cls.base)
        cls.trial=f.build(cls.base)

    def test_exact_speech_and_unchanged_reply(self):
        native=f.source()
        self.assertEqual(native,f.r.rom_bytes()[0x3ccb18:0x3ccb7b])
        self.assertEqual(native[:-14],self.base[f.START+1:f.OLD])
        self.assertEqual(self.trial[f.t.START:f.START],self.base[f.t.START:f.START])
        reply=self.info["resume"]
        self.assertEqual(reply,0x55549f)
        self.assertEqual(self.trial[reply:self.info["limit"]],self.base[f.OLD:f.LIMIT])
        self.assertEqual(self.trial[reply+54:reply+59],bytes.fromhex("4e01502b40"))
        self.assertEqual(self.trial[f.START:f.START+3],bytes.fromhex("4f1d29"))
        self.assertEqual(self.trial[f.START:reply].count(bytes.fromhex("4d3c0013234f300805")),1)
        self.assertEqual([f.a.batch.width(s) for s in f.THANKS],[138,145])
        self.assertEqual([f.a.batch.width(s) for s in f.REPLY],[136,112,73])

    def test_guarded_image(self):
        self.assertEqual(f.r.sha(self.trial),f.SHA)
        restored=bytearray(self.trial)
        for lo,hi in f.AREAS:
            self.assertNotEqual(restored[lo:hi],self.base[lo:hi])
            restored[lo:hi]=self.base[lo:hi]
        self.assertEqual(f.a.army.prev.inventory_heading.checksum(restored),self.base)
        with self.assertRaisesRegex(ValueError,"Expected standalone"):
            f.build(self.trial)
        for p in (f.START,f.OLD+55,f.LIMIT-1,0x541a82):
            damaged=bytearray(self.base)
            damaged[p]^=1
            with self.assertRaises(ValueError):
                f.compile_event(damaged)

    def test_live_titles_and_markers(self):
        self.assertEqual(tuple(self.info["names"].values()),(4,3))
        self.assertEqual(self.trial[0x556200:0x556248],self.base[0x556200:0x556248])
        for pc,slot in self.info["names"].items():
            self.assertEqual(self.trial[pc-2:pc+1],bytes((0x4a,slot,0x24)))
        old=f.bitmap(self.base)
        new=f.bitmap(self.trial)
        self.assertEqual(self.info["bits"],new)
        self.assertEqual((len(old),len(new)),(77,128))
        self.assertEqual(old[:-12],new[:65])
        self.assertEqual(new[-12:],[v+188 for v in old[-12:]])
        self.assertEqual(f.a.event_direct.SLOT.unpack_from(self.trial,f.t.SLOT),(0x5200,0x55,0x5978))

    def test_same_controller_input(self):
        old,_,start=f.t.actions()
        new,shots,newstart=f.actions()
        self.assertEqual(old,new)
        self.assertEqual(start,newstart)
        self.assertEqual([shots[k] for k in f.STAMPS],["speech"+str(i) for i in range(9)])

    @unittest.skipUnless((f.ROOT/"evidence/results.json").exists(),"Requires private audience recordings")
    def test_verified_controls_and_edited_names(self):
        root=f.ROOT/"evidence"
        result=f.verify(root,self.base,self.trial)
        self.assertEqual(result,json.loads((root/"results.json").read_text()))
        self.assertEqual((root/"index.html").read_text(),f.gallery(root,result))
        self.assertEqual(result["routing"],dict(slots=3072,prior=1662,current=128,samples=229379))
        self.assertEqual(result["campaign"]["exchange"],dict(live=[72666,72880],thomas=72899))
        self.assertEqual(result["campaign"]["panels"],[dict(name="Khalid",ink=2872,gap=5),
                                                      dict(name="Thomas",ink=1730,gap=5)])
        self.assertEqual(len(result["edits"]),13)
        for v in result["edits"].values():
            self.assertEqual([p["gap"] for p in v["panels"]],[5,5])
        rows,_=f.t.read(root/"trial",f.SHA)
        rows[72912-51629][5]="5554D7"
        with self.assertRaisesRegex(ValueError,"Changed Thomas"):
            f.follow(rows,self.info)
