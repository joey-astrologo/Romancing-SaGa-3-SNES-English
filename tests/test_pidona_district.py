"""Pidona residents and the CE=3 port diversion."""
import json
import unittest

from tools import pidona_district as q


class DistrictSources(unittest.TestCase):
    def test_exact_speech_and_script_headers(self):
        self.assertEqual(q.source(),q.r.rom_bytes())
        self.assertEqual([row[2]for row in q.DATA.values()],[65722,65731,65740,65756,65822])
        self.assertEqual(q.GATE,bytes.fromhex("33ce33053f"))
        for n in (0x535,0x536,0x537):
            self.assertTrue(q.DATA[n][3].startswith(q.GATE))
        self.assertEqual(q.pages_for(0x536),(("Why can't Ludwig just be king already?",),))
        for wide,sizes in ((True,[208]),(False,[119,86])):
            self.assertEqual([q.a.batch.width(line)for line in q.pages_for(0x536,wide)[0]],sizes)

    def test_steam_pauses(self):
        def differences(t0,alternate):
            return [t for t in range(t0+1,q.SHOTS[-1]+1)if
                    q.keys(t,None,False,alternate)!=q.keys(t,None,True,alternate)]
        self.assertEqual(differences(q.ENTRY,False),[27522,27523,27524,28505,28506,28507])
        self.assertEqual(differences(q.CHECKPOINT,True),[])


@unittest.skipUnless(q.SOURCE.exists(),"Needs the local street trial")
class DistrictTrial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=q.SOURCE.read_bytes()
        cls.info=q.compile_event(cls.base)
        cls.image=q.build(cls.base)

    def test_overlay(self):
        self.assertEqual(q.street.port.ferry.third.myules.catalpa.add_scene(self.base,self.base,q)[0],self.image)
        for wide,digest,count,size in ((True,q.SHA,107,527),(False,q.TWO_LINES,108,528)):
            image=q.build(self.base,wide=wide)
            info=q.compile_event(self.base,wide=wide)
            self.assertEqual(q.r.sha(image),digest)
            self.assertEqual(len(info["script"]),size)
            self.assertEqual(len(info["marks"]),count)
            self.assertEqual(set(info["pauses"]),{0x539,0x535})
            self.assertEqual(q.p.x.markers(image),info["bits"])
            for n,(lo,hi)in info["events"].items():
                orig,end,_,header,_=q.DATA[n]
                self.assertEqual(image[orig:end],self.base[orig:end])
                self.assertEqual(image[lo:lo+len(header)],header)
                self.assertEqual(image[hi],0)
                self.assertEqual(q.a.event_direct.SLOT.unpack_from(image,q.g.f.TABLE+5*n),
                                 (lo&65535,0x53,hi&65535))
                if n in info["pauses"]:
                    pc=info["pauses"][n]
                    self.assertEqual(image[pc:pc+2],b"\x2c\x24")
            for lo,hi in ((0x531fd8,q.START),(0x5327c0,0x534000),(0x5403fb,0x5404b6),(0x5404f8,0x540800)):
                self.assertEqual(image[lo:hi],self.base[lo:hi])

    def test_guarded_ranges(self):
        for addr in (q.START,0x5327ff,0x1325b0,0x1327ff,0x5404b6,0x5404ff,0x3b6951,0x3b6976,
                     0x3b6995,0x3b69cb,0x3b6af8,q.g.f.TABLE+5*0x538,q.g.f.TABLE+5*0x53f):
            copy=bytearray(self.base)
            copy[addr]^=1
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                q.compile_event(copy)
        for target in (q.START,0x532680,0x5327ff):
            copy=bytearray(self.base)
            copy[0x160100:0x160104]=b"\x5c"+target.to_bytes(3,"little")
            with self.assertRaises(ValueError):
                q.compile_event(copy)
        with self.assertRaises(ValueError):
            q.build(self.image)

    @unittest.skipUnless((q.ROOT/"paired/results.json").exists(),"Needs district recordings")
    def test_evidence(self):
        for name,wide in (("paired",True),("paired-A",False)):
            root=q.ROOT/name
            if not (root/"results.json").exists():
                continue
            data=q.verify(root,wide=wide)
            self.assertEqual(data,json.loads((root/"results.json").read_text()))
            self.assertEqual(q.gallery(root,data),(root/"index.html").read_text())
            self.assertEqual(data["routing"],dict(slots=3072,bank53=2632 if wide else 2633,bank55=391,samples=229379))
            self.assertEqual(data["frames"],29545)
            self.assertEqual(data["ink"],{"27515":920,"27575":1178,"28485":1301,"28590":1097,"28790":1003,"29490":971})
            self.assertEqual(data["waits"][-1],["536",29346,29336 if wide else 29338,29515])
            self.assertEqual(data["assisted"]["frames"],1165)
            self.assertEqual(data["assisted"]["ink"],{"28590":1341,"28790":1341,"29490":1341})
            self.assertEqual([entry[0]for entry in data["assisted"]["waits"]],["53F"]*3)

    @unittest.skipUnless((q.ROOT/"paired/results.json").exists(),"Needs district recordings")
    def test_corrupt_routes(self):
        root=q.ROOT/"paired"
        for alternate in (True,False):
            old=q.read(root,q.PARENT,"base",alternate)
            new=q.read(root,q.SHA,"edit",alternate)
            for tick,col,wrong in ((28390,1,"536"),(28391,3,"288"),(28688,5,"5326FF"),
                                   (28720,11,"0"),(29321,8,"1"),(29514,7,"0")):
                row=new[tick-(q.CHECKPOINT if alternate else 0)]
                orig=row[col]
                row[col]=wrong
                with self.subTest(tick=tick),self.assertRaises(ValueError):
                    q.compare(old,new,self.info,alternate=alternate)
                row[col]=orig
