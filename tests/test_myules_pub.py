"""Protect the Myules bartender and each of the three controller choices."""
import json
import unittest

from tools import myules_pub as m


class MyulesTexts(unittest.TestCase):
    def test_town_specific_match(self):
        speech,clue=m.source()
        rom=m.r.rom_bytes()
        self.assertEqual(rom[0x3b48be:0x3b48e7],speech)
        self.assertEqual(rom[0x3b4994:0x3b49be],clue)
        self.assertEqual(len(m.COPIES),12)
        self.assertEqual(" ".join(m.GREETING),"Welcome to the Traveling Myules.")
        self.assertEqual([m.a.batch.width(row)for row in m.RUMOR],[142,161,166,171])


@unittest.skipUnless(m.SOURCE.is_file(),"Needs private Dogwood gate trial")
class MyulesPub(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=m.SOURCE.read_bytes()
        cls.image=m.build(cls.base)
        cls.info=m.compile_event(cls.base)

    def test_dispatch_and_end_guard(self):
        self.assertEqual(m.r.sha(self.image),m.SHA)
        self.assertEqual(self.info["events"],{0x4cd:(0x536550,0x5365f2),0x4d1:(0x5365f2,0x5366c4)})
        self.assertEqual(self.info["menu"],0x5365dc)
        for event,(start,end)in self.info["events"].items():
            self.assertEqual(m.a.event_direct.SLOT.unpack_from(self.image,m.f.TABLE+5*event),
                             (start&65535,0x53,end&65535))
        self.assertEqual(self.image[m.START:m.START+11],self.base[0x3b48b3:0x3b48be])
        self.assertEqual(self.image[0x5365dc:0x5365f2],self.base[0x3b48e7:0x3b48fd])
        self.assertEqual(self.image[0x5365f2:0x5365fc],self.base[0x3b498a:0x3b4994])
        self.assertEqual(self.image[0x5366c4],0)
        self.assertEqual(self.base[0x5366c4],0xa0)
        self.assertEqual(len(self.info["marks"]),69)
        self.assertEqual(m.p.x.markers(self.image),self.info["bits"])
        for pc in self.info["marks"]:
            self.assertIn(self.image[pc],range(0x50,0x60))
            last=pc+1
            while self.image[last]&0x80:
                last+=1
            self.assertLessEqual(last,0x5366c4)

    def test_other_towns_and_protection(self):
        restored=bytearray(self.image)
        for lo,hi in m.AREAS:
            self.assertNotEqual(restored[lo:hi],self.base[lo:hi])
            restored[lo:hi]=self.base[lo:hi]
        self.assertEqual(m.a.army.prev.inventory_heading.checksum(restored),self.base)
        self.assertEqual(self.image[0x300000:0x400000],self.base[0x300000:0x400000])
        for event in m.COPIES:
            pos=m.f.TABLE+event*5
            self.assertEqual(self.image[pos:pos+5]!=self.base[pos:pos+5],event==0x4cd)
        for address in (m.START,0x536426,0x136426,0x5366c4,0x5367ff,0x536800,0x540c7e,0x540cff,
                        m.gate.SLOT,m.f.TABLE+0x4ce*5,0x3b48e7,0x3b48fd,0x3b4996):
            bad=bytearray(self.base)
            bad[address]^=1
            with self.subTest(address=address),self.assertRaises(ValueError):
                m.compile_event(bad)
        with self.assertRaisesRegex(ValueError,"Expected Dogwood gate"):
            m.build(self.image)

    @unittest.skipUnless((m.ROOT/"evidence/results.json").exists(),"Needs Myules recordings")
    def test_route_and_timing(self):
        root=m.ROOT/"evidence"
        result=m.verify(root)
        self.assertEqual(result,json.loads((root/"results.json").read_text()))
        self.assertEqual(m.gallery(root,result),(root/"index.html").read_text())
        self.assertEqual(result["records"]["Katarina"],dict(field=21240,pictures=13))
        self.assertEqual(result["ink"],dict(menu=[1845,502],part=[1845,344],banter=[1845,183],rumor=[2762,0]))
        self.assertEqual(result["routing"],dict(slots=3072,bank53=1901,bank55=391,samples=229379))
        self.assertEqual(len(result["pulses"]),26)
        for i,tick in enumerate((20150,20162)):
            self.assertEqual([int(t)for t,accepted in result["pulses"].items()if accepted[i]],
                             list(range(tick,20172)))
        left=m.read(root/"Katarina-control",m.PARENT,"cold")
        right=m.read(root/"Katarina-trial",m.SHA,"cold")
        for frame,col,text in ((19936,5,"53655F"),(20159,5,"5366C6"),(20320,7,"1"),(20559,1,"B31"),
                               (20973,5,"FB48F3"),(21090,11,"wrong")):
            old=right[frame][col]
            right[frame][col]=text
            with self.subTest(frame=frame),self.assertRaises(ValueError):
                m.check_scene(left,right,"cold",self.info)
            right[frame][col]=old
