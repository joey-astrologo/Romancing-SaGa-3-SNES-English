"""Guarded Pidona fares and the original Ryblov branch."""
import json
import unittest

from tools import pidona_port as q
from tools import latin


class PortSource(unittest.TestCase):
    def test_steam_and_places(self):
        names=q.source()
        self.assertEqual(len(q.LINES),12)
        self.assertEqual([names[slot][2]for slot in q.SLOTS],list(q.DEST))
        self.assertEqual(q.DEST,("Ryblov","Myules","Wilmington","Yarmouth","Faros","Zweig","Vanguard","Great Arch"))
        self.assertEqual(q.FARES,(100,200,200,300,300,500,500,1000))
        self.assertEqual(q.VANGUARD[0],"Ship to Vanguard?")
        self.assertEqual(q.OBJECTION,"But I don't wanna go!")

    def test_fourteen_pixel_labels(self):
        # Reassemble each 16x16 source tile at the native 14-pixel advance.
        for slot,(_,raw,text)in q.source().items():
            count=len(raw.rstrip(b"P"))
            data=q.ticket_masks(text,count)
            self.assertEqual(len(data),64*count)
            visible=set()
            for i in range(count):
                for y in range(16):
                    for x in range(16):
                        j=i*64+(x//8)*32+y*2
                        if data[j+1]&(128>>(x%8)):
                            self.assertLess(x,14)
                            visible.add((i*14+x,y))
            self.assertEqual(visible,latin.compose(text,q.a.batch.FONT)[0],slot)
        with self.assertRaises(ValueError):
            q.ticket_masks("Great Arch",4)


@unittest.skipUnless(q.SOURCE.exists(),"Needs local Redwood")
class PortTrial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=q.SOURCE.read_bytes()
        cls.info=q.compile_event(cls.base)
        cls.image=q.build(cls.base)

    def test_limits_and_prior_events(self):
        self.assertEqual(q.r.sha(self.image),q.SHA)
        self.assertEqual(q.ferry.third.myules.catalpa.add_scene(self.base,self.base,q)[0],self.image)
        self.assertEqual(len(self.info["script"]),429)
        self.assertEqual(len(self.info["vanguard"]),91)
        self.assertEqual(len(self.info["marks"]),50)
        self.assertEqual(q.p.x.markers(self.image),self.info["bits"])
        self.assertEqual(set(self.info["events"]),{0x4f6,0x51e,0x8cd})
        for n,(lo,hi)in self.info["events"].items():
            self.assertEqual(self.image[hi],0)
            self.assertEqual(q.a.event_direct.SLOT.unpack_from(self.image,q.g.f.TABLE+n*5),
                             (lo&65535,0x53,hi&65535))
        self.assertEqual(self.image[0x532000:q.MISSED],self.base[0x532000:q.MISSED])
        self.assertEqual(self.image[0x531c30:q.START],self.base[0x531c30:q.START])
        self.assertEqual(self.image[q.FALLBACK:q.FALLBACK+4],bytes.fromhex("5c00d05d"))
        self.assertIn(self.base[q.FALLBACK:q.FALLBACK+4],self.image[q.CODE:q.TABLE])
        self.assertIn(bytes.fromhex("5c6620ff"),self.image[q.CODE:q.TABLE])

    def test_native_mechanics_and_names(self):
        start=self.info["welcome"]
        menu=self.info["menu"]
        self.assertEqual(self.image[start:start+124],self.base[0x3b5425:0x3b54a1])
        self.assertEqual(self.image[menu:menu+57],self.base[0x3b54a6:0x3b54df])
        self.assertEqual(self.image[q.MISSED:q.MISSED+12],self.base[0x3b6150:0x3b615c])
        self.assertEqual(self.image[0x3b6150:0x3b61d8],self.base[0x3b6150:0x3b61d8])
        self.assertEqual(self.image[0x3c4270:0x3c428a],self.base[0x3c4270:0x3c428a])
        self.assertEqual(len(self.info["table"]),128)
        self.assertEqual(len(self.info["masks"]),2560)
        names=q.source()
        for i,slot in enumerate(q.SLOTS):
            pos,raw,text=names[slot]
            self.assertEqual(self.image[pos:pos+10],raw)
            resume,limit,end=q.struct.unpack_from("<HHH",self.image,q.TABLE+i*16)
            self.assertEqual(self.image[0x530000+resume-2:0x530000+resume],bytes([0x3b,slot]))
            self.assertEqual(limit,0x1f60)
            self.assertEqual(end,0xd56d+len(raw.rstrip(b"P")))

    def test_storage_and_fallback_guards(self):
        for addr in (q.START,0x131fff,q.MISSED,0x1321ff,q.CODE,0x1ddfff,0x5403c5,0x54043a,
                     q.FALLBACK,0x3f2066,0x3b542f,0x3c4fb8,0x3b6160,4005342,
                     q.g.f.TABLE+5*0x4f6,q.g.f.TABLE+5*0xaac):
            copy=bytearray(self.base)
            copy[addr]^=1
            with self.assertRaises(ValueError):
                q.compile_event(copy)
        copy=bytearray(self.base)
        copy[0x160100:0x160104]=bytes.fromhex("5c00d05d")
        with self.assertRaises(ValueError):
            q.references(copy)
        with self.assertRaises(ValueError):
            q.build(self.image)

    @unittest.skipUnless((q.ROOT/"paired/results.json").exists(),"Needs port recordings")
    def test_all_evidence(self):
        root=q.ROOT/"paired"
        report=q.verify(root)
        self.assertEqual(report,json.loads((root/"results.json").read_text()))
        self.assertEqual(q.gallery(root,report),(root/"index.html").read_text())
        self.assertEqual(q.comparison(root),(root/"spacing.html").read_text())
        self.assertEqual(report["routing"],dict(slots=3072,bank53=2488,bank55=391,samples=229379))
        self.assertEqual(report["gaps"],[[51,50,8,50,50,37,35,8],[70,69,50,55,75,74,56,46]])
        records=report["records"]
        self.assertEqual(sum(v["field"]for v in records.values()),49680)
        self.assertEqual([records[str(i)]["funds"]for i in range(8)],[2100-v for v in q.FARES])
        self.assertEqual([records[str(i)]["party"]for i in range(8)],[1]+[2]*7)
        self.assertEqual([records[str(i)]["selected"]for i in range(8)],[328,337,449,383,268,298,399,436])
        self.assertEqual(records["poor"]["funds"],99)
        self.assertEqual(records["lost"]["funds"],2100)
        self.assertEqual(report["taps"],{"25297":[False,False],"25298":[True,False],
                                         "25306":[True,False],"25307":[True,True]})
        old=q.read(root/"base/1",q.PARENT,"1")
        new=q.read(root/"edit/1",q.SHA,"1")
        for tick,col,wrong in ((25471,5,"7ED56F"),(25594,5,"531F28"),(25800,11,"0"),(27269,2,"004")):
            orig=new[tick-q.ENTRY][col]
            new[tick-q.ENTRY][col]=wrong
            with self.assertRaises(ValueError):
                q.compare(old,new,"1",self.info)
            new[tick-q.ENTRY][col]=orig
