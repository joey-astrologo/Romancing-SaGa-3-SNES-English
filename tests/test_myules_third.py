"""Live names, branch guards and timing in the Myules recruitment."""
import json
import unittest

from tools import myules_third as m


class ThirdSource(unittest.TestCase):
    def test_steam(self):
        self.assertEqual(m.source(),m.r.rom_bytes())
        self.assertEqual(len(m.LINES),23)
        self.assertEqual(len(m.WORDS),26)
        self.assertEqual(len(set(m.FIRST)),8)
        self.assertEqual(m.ALIASES,("Sherbert","Mille Feuille","Candy","Crepe",
                                    "Souffle","Bavarois","Eclair","Tarte"))
        self.assertEqual(m.aliases()[-1][2],"friends")
        for i in range(8):
            frames=m.pages(i,4)
            self.assertEqual(max(frames),20736 if i==2 else 21590 if i in (1,3,5,6)else 21440)
            self.assertIn("friends"," ".join(frames[20390][0]))
            if i==2:
                self.assertEqual(frames[20736][1][-1],"Bleah!")
            else:
                tick=21590 if i==6 else 21440
                self.assertEqual(frames[tick][1][-1],"Souffle.")

    def test_live_gaps(self):
        from tools.latin import compose
        gaps=[]
        for message in m.WORDS.values():
            for line in message.replace("/","|").split("|"):
                if " friends" not in line:
                    continue
                prefix=line.split(" friends")[0]
                left=max(x for x,y in compose(prefix,m.a.batch.FONT)[0])
                right=min(x for x,y in compose(line,m.a.batch.FONT)[0]if x>left)
                gaps.append(right-left-1)
        self.assertEqual(gaps,[5]*8)


@unittest.skipUnless(m.SOURCE.exists(),"Needs private Myules")
class ThirdEncounter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=m.SOURCE.read_bytes()
        cls.image=m.build(cls.base)
        cls.info=m.compile_event(cls.base)

    def test_area_and_script_limits(self):
        self.assertEqual(m.r.sha(self.image),m.SHA)
        self.assertEqual(len(self.info["marks"]),329)
        self.assertEqual(len(set(self.info["marks"])),329)
        self.assertEqual(len(self.info["events"]),18)
        self.assertEqual({k:len(v)for k,v in self.info["payloads"].items()},{m.MAIN:728,m.OTHER:1072})
        self.assertEqual(m.p.x.markers(self.image),self.info["bits"])
        self.assertEqual(m.myules.catalpa.add_scene(self.base,self.base,m)[0],self.image)
        for lo,hi in m.AREAS:
            self.assertFalse(any(lo<b and a<hi for part in m.myules.PARTS for a,b in part.AREAS))
        for n,(lo,hi)in self.info["events"].items():
            self.assertEqual(m.a.event_direct.SLOT.unpack_from(self.image,m.g.f.TABLE+n*5),
                             (lo&65535,0x53,hi&65535))
            self.assertEqual(self.image[hi],0)
        self.assertEqual(set(self.info["events"]),{0x8cf,0x8d0,*range(0x8dc,0x8e7),*range(0x8e8,0x8ed)})
        self.assertEqual(self.image[0x535cc0:0x535cc6],self.base[0x3c5004:0x3c500a])

    def test_original_roll_and_name_guards(self):
        addr=self.info["alias"]
        self.assertEqual(self.image[addr-24:addr+26],self.base[0x3c5064:0x3c5096])
        self.assertEqual(len(self.info["resumes"]),9)
        for address,(event,start)in self.info["resumes"].items():
            self.assertEqual(self.image[address-2:address],bytes.fromhex("4aff"))
            self.assertIn(event,(0x8dc,0x8dd,0x8de,0x8df,0x8e0,0x8e5))
            self.assertTrue(0x8280<=start<=0x8f80)
        self.assertEqual(len(self.info["masks"]),0xd80)
        for i,(offset,raw,name)in enumerate(m.aliases()[:-1]):
            self.assertEqual(self.image[offset:offset+8],raw)
            end,start=m.struct.unpack_from("<HH",self.image,m.ALIAS+12*i)
            size=len(raw.rstrip(b"P"))
            self.assertEqual(end,0xd56d+size)
            masks=m.a.name_window.default_masks(name+".",m.a.batch.FONT,size)
            self.assertEqual(self.image[0x5d0000+start:0x5d0000+start+64*size],masks)

    def test_reject_collisions(self):
        for addr in (0x535cc0,0x135ffe,0x531800,0x131fff,0x5d8000,0x1d8fff,0x540300,
                     0x540bff,0x3c5004,0x3c531e,m.g.f.TABLE+0x8e2*5,m.aliases()[0][0]):
            bad=bytearray(self.base)
            bad[addr]^=1
            with self.assertRaises(ValueError):
                m.compile_event(bad)
        bad=bytearray(self.base)
        bad[0x1d0040:0x1d0044]=bytes.fromhex("5c00805d")
        with self.assertRaises(ValueError):
            m.references(bad)
        with self.assertRaises(ValueError):
            m.build(self.image)

    @unittest.skipUnless((m.ROOT/"paired/results.json").exists(),"Needs recruitment recordings")
    def test_evidence(self):
        root=m.ROOT/"paired"
        details=m.verify(root)
        self.assertEqual(details,json.loads((root/"results.json").read_text()))
        self.assertEqual(m.gallery(root,details),(root/"index.html").read_text())
        self.assertEqual(details["routing"],dict(slots=3072,bank53=2352,bank55=391,samples=229379))
        records=details["records"]
        self.assertEqual(len(records),17)
        self.assertEqual(records["cold"]["field"],21950)
        self.assertEqual(records["cold"]["alias"],"Souffle")
        self.assertEqual(sum(len(record["ink"])for record in records.values()),162)
        self.assertEqual([records[str(i)]["exit"]for i in range(8)],list(m.EXIT))
        self.assertEqual([records["roll"+str(i)]["alias"]for i in range(8)],list(m.ALIASES))
        self.assertIsNone(records["2"]["alias"])
        old=m.read(root/"base/6",m.PARENT,"6")
        new=m.read(root/"edit/6",m.SHA,"6")
        for tick,col,bad in ((20139,5,"535A00"),(20600,7,"0"),(21460,9,"00"),(21610,1,"B3B"),(21625,11,"0")):
            before=new[tick-m.ENTRY][col]
            new[tick-m.ENTRY][col]=bad
            with self.assertRaises(ValueError):
                m.compare(old,new,6,4,self.info)
            new[tick-m.ENTRY][col]=before
