"""Steam's directions to House Claudius and the two callers of 534."""
import json
import unittest

from tools import pidona_street as q


class StreetSource(unittest.TestCase):
    def test_steam_and_japanese(self):
        self.assertEqual(q.source(),q.r.rom_bytes())
        self.assertEqual(q.LINES,(65715,65747))
        self.assertEqual(q.GUARD,("This is the Royal Palace.",))
        self.assertEqual(" ".join(q.MANSION),
                         "The mansion to the right of the Royal Palace once belonged to House Claudius.")
        self.assertEqual([q.a.batch.width(s)for s in q.GUARD+q.MANSION],[133,131,105,74,99])

    def test_extra_press(self):
        changed=[i for i in range(q.ENTRY+1,q.SHOTS[-1]+1)
                 if q.keys(i,None,False)!=q.keys(i,None,True)]
        self.assertEqual(changed,[26114,26115,26116])
        for i in changed:
            self.assertEqual(q.keys(i,None,True),q.a.CORE.A)
            self.assertIsNone(q.keys(i,None,False))


@unittest.skipUnless(q.SOURCE.exists(),"Needs the local port trial")
class StreetTrial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=q.SOURCE.read_bytes()
        cls.info=q.compile_event(cls.base)
        cls.image=q.build(cls.base)

    def test_script_and_earlier_events(self):
        self.assertEqual(q.r.sha(self.image),q.SHA)
        self.assertEqual(q.port.ferry.third.myules.catalpa.add_scene(self.base,self.base,q)[0],self.image)
        self.assertEqual(self.info["events"],{0x534:(0x532500,0x53252b),0x538:(0x53252c,0x5325ae)})
        self.assertEqual(len(self.info["script"]),175)
        self.assertEqual(len(self.info["marks"]),37)
        self.assertEqual(q.p.x.markers(self.image),self.info["bits"])
        self.assertEqual(self.info["pause"],0x53258d)
        self.assertEqual(self.image[0x53258d:0x53258f],b"\x2c\x24")
        for event,(lo,hi)in self.info["events"].items():
            self.assertEqual(self.image[lo],0x4d)
            self.assertEqual(self.image[hi],0)
            self.assertEqual(q.a.event_direct.SLOT.unpack_from(self.image,q.g.f.TABLE+5*event),
                             (lo&65535,0x53,hi&65535))
        for lo,hi in (*q.NATIVE.values(),(0x531fd8,0x532500),(0x5403fb,0x5404a0)):
            self.assertEqual(self.image[lo:hi],self.base[lo:hi])

    def test_collisions(self):
        for addr in (q.START,0x5327ff,0x132500,0x1327ff,0x5404a0,0x5404ff,0x3b6947,0x3b69aa,
                     q.g.f.TABLE+5*0x534,q.g.f.TABLE+5*0x538,q.g.f.TABLE+5*0x95f):
            copy=bytearray(self.base)
            copy[addr]^=1
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                q.compile_event(copy)
        copy=bytearray(self.base)
        copy[0x160100:0x160104]=bytes.fromhex("5c002553")
        with self.assertRaises(ValueError):
            q.compile_event(copy)
        with self.assertRaises(ValueError):
            q.build(self.image)

    @unittest.skipUnless((q.ROOT/"paired/results.json").exists(),"Needs the paired street recordings")
    def test_controller_pairs(self):
        root=q.ROOT/"paired"
        report=q.verify(root)
        self.assertEqual(report,json.loads((root/"results.json").read_text()))
        self.assertEqual(q.gallery(root,report),(root/"index.html").read_text())
        self.assertEqual(report["routing"],dict(slots=3072,bank53=2525,bank55=391,samples=229379))
        self.assertEqual(report["frames"],27240)
        self.assertEqual(report["waits"],[[26060,26785,27026],[26125,26787,27028]])
        self.assertEqual(report["taps"],{"26787":[False,False],"26788":[True,False],
                                         "26789":[True,False],"26790":[True,True]})
        self.assertEqual(report["ink"],{"26100":1429,"26199":1297,"26930":581,"27150":581})
        old=q.read(root/"base",q.PARENT,"base")
        new=q.read(root/"edit",q.SHA,"edit")
        for tick,col,wrong in ((26031,5,"FB69AB"),(26035,5,"532531"),(26113,14,"None"),(26114,5,"53258F"),
                               (26776,3,"376"),(26964,7,"0"),(27017,1,"538"),(27239,11,"0")):
            orig=new[tick][col]
            new[tick][col]=wrong
            with self.subTest(tick=tick),self.assertRaises(ValueError):
                q.compare(old,new,self.info)
            new[tick][col]=orig
