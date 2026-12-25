"""The Myules ticket lists, town replies and arrival state."""
import json
import unittest

from tools import myules_ferry as m
from tools import latin


class MyulesSource(unittest.TestCase):
    def test_steam(self):
        places=m.source()
        self.assertEqual(len(m.LINES),11)
        self.assertEqual(m.CHOICES,("To Zweig.","To Pidona.","Leave."))
        self.assertEqual([places[n][2]for n in (0,20)],["Pidona","Zweig"])
        self.assertEqual(m.QUESTION,"Gonna set sail with us?")
        self.assertEqual(" ".join(m.GIRL),"A girl wearing the most peculiar clothing has been roaming around town lately.")

    def test_live_name_spaces(self):
        for row in (*m.CHOICES[:2],m.PORT[1]):
            ink=latin.compose(row,m.a.batch.FONT)[0]
            for i,c in enumerate(row):
                if c==" ":
                    last=max(x for x,y in latin.compose(row[:i],m.a.batch.FONT)[0])
                    first=min(x for x,y in ink if x>last)
                    self.assertEqual(first-last-1,5)

    def test_extra_advance_only_on_the_girl_rumor(self):
        for mode in m.MODES:
            self.assertEqual([tick for tick in range(m.ENTRY+1,m.shots(mode)[-1]+1)
                              if m.keys(tick,None,mode,False)!=m.keys(tick,None,mode,True)],
                             [22660,22661,22662]if mode=="girl"else [])


@unittest.skipUnless(m.SOURCE.exists(),"Needs Hemlock recruitment")
class FerryTrial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=m.SOURCE.read_bytes()
        cls.image=m.build(cls.base)
        cls.info=m.compile_event(cls.base)

    def test_ranges(self):
        self.assertEqual(m.r.sha(self.image),m.SHA)
        self.assertEqual(len(self.info["script"]),497)
        self.assertEqual(len(self.info["marks"]),86)
        self.assertEqual(self.info["bits"],m.p.x.markers(self.image))
        self.assertEqual(set(self.info["events"]),{0x4c2,0x4c5,0x4c6,0x4d2,0x4d3,0x4d4})
        self.assertEqual(m.third.myules.catalpa.add_scene(self.base,self.base,m)[0],self.image)
        for event,(lo,hi)in self.info["events"].items():
            self.assertEqual(m.a.event_direct.SLOT.unpack_from(self.image,m.g.f.TABLE+event*5),
                             (lo&65535,0x53,hi&65535))
            self.assertEqual(self.image[hi],0)
        for event,size in ((0x4c2,23),(0x4c5,8),(0x4c6,8)):
            end=self.info["events"][event][1]
            original=m.NATIVE[event][1]
            self.assertEqual(self.image[end-size:end],self.base[original-size:original])
        self.assertEqual(self.image[0x3b45fa:0x3b46f1],self.base[0x3b45fa:0x3b46f1])
        self.assertEqual(self.image[0x3b49be:0x3b4a2c],self.base[0x3b49be:0x3b4a2c])

    def test_live_commands_and_older_readers(self):
        self.assertEqual(len(self.info["table"]),84)
        self.assertEqual(len(self.info["masks"]),1536)
        for i,(event,pc,slot,index)in enumerate(self.info["records"]):
            self.assertEqual(self.image[pc-2:pc],bytes([0x3b,slot]))
            lo,end=m.struct.unpack_from("<HH",self.image,m.TABLE+14*i)
            self.assertEqual(lo,pc&65535)
            self.assertEqual(end,self.info["events"][event][1]&65535)
            self.assertEqual(index%64,0)
        for pc,(prior,new)in m.JUMPS.items():
            self.assertEqual(self.base[pc:pc+4],b"\x5c"+prior.to_bytes(3,"little"))
            self.assertEqual(self.image[pc:pc+4],b"\x5c"+new.to_bytes(3,"little"))
            self.assertIn(self.base[pc:pc+4],self.image[0x5dc000:m.TABLE])

    def test_guard_failures(self):
        for offset in (0x531c30,0x131fff,0x5dc000,0x1dcfff,0x540386,0x5403ff,0x3b4633,
                       0x3b49bf,0x3b467a,4005312,4005512,m.g.f.TABLE+5*0x4c6):
            bad=bytearray(self.base)
            bad[offset]^=1
            with self.assertRaises(ValueError):
                m.compile_event(bad)
        bad=bytearray(self.base)
        bad[0x30100:0x30104]=bytes.fromhex("5c00c05d")
        with self.assertRaises(ValueError):
            m.references(bad)
        with self.assertRaises(ValueError):
            m.build(self.image)

    @unittest.skipUnless((m.ROOT/"paired/results.json").exists(),"Needs recorded ferry routes")
    def test_replays(self):
        root=m.ROOT/"paired"
        report=m.verify(root)
        self.assertEqual(report,json.loads((root/"results.json").read_text()))
        self.assertEqual(m.gallery(root,report),(root/"index.html").read_text())
        self.assertEqual(report["routing"],dict(slots=3072,bank53=2438,bank55=391,samples=229379))
        records=report["records"]
        self.assertEqual(sum(v["field"]for v in records.values()),37830)
        self.assertEqual(sum(len(v["ink"])for v in records.values()),20)
        self.assertEqual(records["pidona"]["arrival"],"004")
        self.assertEqual(records["zweig"]["arrival"],"0C3")
        self.assertEqual(records["leave"]["arrival"],"061")
        self.assertEqual(records["cancel"]["arrival"],"061")
        self.assertEqual(records["pidona"]["ink"]["23475"],[1133,248])
        self.assertEqual(records["thomas"]["ready"],[23291]*2)
        self.assertEqual(records["khalid"]["ready"],[23294]*2)
        self.assertTrue(all(v["funds"]==2100 for v in records.values()))
        old=m.read(root/"base/zweig",m.PARENT,"zweig","base")
        new=m.read(root/"edit/zweig",m.SHA,"zweig","edit")
        for tick,col,bad in ((23282,9,"0"),(23304,5,"531C7B"),(23491,11,"0"),(24935,2,"004"),(25132,7,"1")):
            before=new[tick-m.ENTRY][col]
            new[tick-m.ENTRY][col]=bad
            with self.assertRaises(ValueError):
                m.compare(old,new,"zweig",self.info)
            new[tick-m.ENTRY][col]=before


REDWOOD=m.r.WORK/"redwood/trial"
PARENT="7fa3b7783d4fe44c0b12c3c4c61d2c22285f4fd16eec39807c76198e18df4629"
CANDIDATE="dfb1523e37c92166b6f4c46e321e0d446baa5103a188fdaf30129ef04454e1e6"


@unittest.skipUnless((REDWOOD/"ferry/results.json").exists(),"Needs paired Redwood evidence")
class FerryJoined(unittest.TestCase):
    def test_recruitment_and_ferry(self):
        root=REDWOOD/"ferry"
        base=(REDWOOD/"no-ferry.sfc").read_bytes()
        self.assertEqual((root/"test.sfc").read_bytes(),(REDWOOD/"test.sfc").read_bytes())
        report=m.verify_join(root,base,parent=PARENT,candidate=CANDIDATE)
        self.assertEqual(report,json.loads((root/"results.json").read_text()))
        self.assertEqual(m.gallery(root,report),(root/"index.html").read_text())
        self.assertEqual(len(report["third"]),17)
        self.assertEqual(sum(v["frames"]for v in report["third"].values()),51006)
        self.assertEqual(sum(v["screens"]for v in report["third"].values()),195)
        self.assertTrue(all(v["different_wram"]==0 for v in report["third"].values()))
