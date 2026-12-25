"""Test the quest clues separately from the Pidona room translation."""
import json
import unittest

from tools import pidona_clue as q


class ClueSources(unittest.TestCase):
    def test_steam_and_sfc(self):
        self.assertEqual(q.source(),q.r.rom_bytes())
        self.assertEqual([v[2]for v in q.DATA.values()],[65520,65527,65548,65561,70242])
        self.assertEqual(q.QUEST[70236],"checkInventory $EC;ピドナジュエル")
        self.assertEqual(q.QUEST[70250],"inc $<fpidona>")
        self.assertEqual(q.QUEST[40247],"checkFlag $<fpidona>$22")
        self.assertEqual(q.DATA[0x52f][-1][0],q.DATA[0x88a][-1][0])
        self.assertEqual(" ".join(q.DATA[0x88a][-1][1]),
                         "If you wish to learn more, go to the inn and ask for a free night's stay.")
        self.assertEqual(" ".join(q.DATA[0x52f][-1][1]),
                         "...If you wish to learn more, head to the nearby shop and ask for a Pidona jewel.")
        for *_,width,pages in q.DATA.values():
            for page in pages:
                self.assertTrue(all(q.a.batch.width(row)<=16*width for row in page))

    def test_inputs_and_progress(self):
        self.assertEqual(q.keys(32856,None,"clue"),q.a.CORE.A)
        self.assertEqual(q.keys(32856,None,"nosale"),q.street.port.ferry.PAD["b"])
        self.assertEqual(q.keys(31220,None,"clue"),q.a.CORE.A)
        self.assertIsNone(q.keys(31220,None,"nohint"))
        self.assertIsNone(q.keys(33250,None,"nosale"))
        for mode,flag in zip(q.MODES,[0,0x42,0x41,0]):
            for trial in (False,True):
                self.assertEqual(q.value(mode,trial,29158),0)
                self.assertEqual(q.value(mode,trial,34699),flag)


@unittest.skipUnless(q.SOURCE.exists(),"Needs the corrected Cinnamon cartridge")
class ClueTrial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=q.SOURCE.read_bytes()
        cls.info=q.compile_event(cls.base)
        cls.image=q.build(cls.base)

    def test_headers_and_quest_commands(self):
        self.assertEqual(q.r.sha(self.image),q.SHA)
        self.assertEqual(q.street.port.ferry.third.myules.catalpa.add_scene(self.base,self.base,q)[0],self.image)
        self.assertEqual(len(self.info["script"]),709)
        self.assertEqual(len(self.info["marks"]),133)
        self.assertEqual(q.p.x.markers(self.image),self.info["bits"])
        self.assertEqual(set(self.info["pauses"]),{0x52f,0x88a})
        for n,(lo,hi)in self.info["events"].items():
            orig,end,_,_,head,tail,_,_=q.DATA[n]
            self.assertEqual(self.image[orig:end],self.base[orig:end])
            self.assertEqual(self.image[lo:lo+len(head)//2].hex(),head)
            self.assertEqual(self.image[hi-len(tail)//2:hi].hex(),tail)
            self.assertEqual(self.image[hi],0)
            self.assertEqual(q.a.event_direct.SLOT.unpack_from(self.image,q.g.f.TABLE+5*n),
                             (lo&65535,0x53,hi&65535))
        for lo,hi in ((0x533000,q.START),(0x540600,0x540778),(0x3c3949,0x3c4190),
                      (q.g.f.TABLE+0x86b*5,q.g.f.TABLE+0x880*5)):
            self.assertEqual(self.image[lo:hi],self.base[lo:hi])

    def test_guards(self):
        for addr in (q.START-1,q.START,0x533eff,0x133bc0,0x133eff,0x540778,0x5407df,
                     0x3b670d,0x3b6757,0x3b6793,0x3c42c7,0x3c4308,q.g.f.TABLE+5*0x88a):
            copy=bytearray(self.base)
            copy[addr]^=1
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                q.compile_event(copy)
        copy=bytearray(self.base)
        copy[0x160100:0x160104]=bytes.fromhex("5cc03b53")
        with self.assertRaises(ValueError):
            q.compile_event(copy)
        with self.assertRaises(ValueError):
            q.build(self.image)

    @unittest.skipUnless((q.ROOT/"paired/results.json").exists(),"Needs paired recordings")
    def test_controller_and_assisted_paths(self):
        root=q.ROOT/"paired"
        report=q.verify(root)
        self.assertEqual(report,json.loads((root/"results.json").read_text()))
        self.assertEqual(q.gallery(root,report),(root/"index.html").read_text())
        self.assertEqual(report["routing"],dict(slots=3072,bank53=2710,bank55=391,samples=229379))
        for mode,inn,price in zip(q.MODES,("882","86C","882","882"),(500,500,0,500)):
            result=report["results"][mode]
            self.assertEqual(result["frames"],34700 if mode=="cold"else 5543)
            self.assertEqual(result["inn"],inn)
            self.assertEqual(result["funds"],2100-price)
            self.assertEqual(result["jewel"],bool(price))
        self.assertEqual(report["results"]["clue"]["ink"],
                         {"29295":1794,"31205":1141,"31405":2481,"33197":1141,"33425":2695})
        self.assertEqual(report["results"]["cold"]["ink"],{"29295":658,"31205":739})
        left,_=q.read(root/"base/clue",q.PARENT,"clue",False)
        right,_=q.read(root/"edit/clue",q.SHA,"clue",True)
        for t,col,wrong in ((29161,1,"52D"),(31051,5,"FB675B"),(31052,11,"0"),(32550,2,"006"),
                            (32952,7,"0"),(33122,5,"533DAB"),(34285,1,"882")):
            row=right[t-q.ENTRY]
            prior=row[col]
            row[col]=wrong
            with self.subTest(t=t),self.assertRaises(ValueError):
                q.compare(left,right,"clue",self.info)
            row[col]=prior

    @unittest.skipUnless((q.ROOT/"rooms/results.json").exists(),"Needs the independent rooms comparison")
    def test_rooms(self):
        root=q.ROOT/"rooms"
        report=q.verify(root,rooms=True)
        report["comparison"]=q.compare_rooms()
        self.assertEqual(report,json.loads((root/"results.json").read_text()))
        self.assertEqual(report["routing"],dict(slots=3072,bank53=2765,bank55=391,samples=229379))
        self.assertEqual(report["comparison"],dict(inn=34285,greeting=[34303,34310],choice=[34475,34469]))
        self.assertEqual(q.gallery(root,report),(root/"index.html").read_text())
