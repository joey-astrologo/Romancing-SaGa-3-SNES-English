"""The second encounter retains the speaker gate and all eight replies."""
import json
import unittest

from tools import myules_second as m


class SecondSource(unittest.TestCase):
    def test_steam(self):
        self.assertEqual(m.source(),m.r.rom_bytes())
        self.assertEqual(len(set(m.REPLIES)),8)
        self.assertEqual(len(m.ACTORS),8)
        self.assertEqual(m.CATCH,"But I caught you!")
        self.assertEqual(m.EVENT[4],m.EVENT[7])
        self.assertEqual(m.EVENT[5],m.EVENT[6])


@unittest.skipUnless(m.SOURCE.exists(),"Needs private Dogwood")
class SecondEncounter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=m.SOURCE.read_bytes()
        cls.image=m.build(cls.base)
        cls.info=m.compile_event(cls.base)

    def test_area_and_script_limits(self):
        self.assertEqual(m.r.sha(self.image),m.SHA)
        self.assertEqual(len(self.info["marks"]),100)
        self.assertEqual(len(self.info["script"]),662)
        self.assertEqual(m.p.x.markers(self.image),self.info["bits"])
        restored=bytearray(self.image)
        for lo,hi in m.AREAS:
            restored[lo:hi]=self.base[lo:hi]
            self.assertFalse(any(lo<b and a<hi for a,b in m.chase.AREAS))
        self.assertEqual(m.a.army.prev.inventory_heading.checksum(restored),self.base)
        for n,(lo,hi)in self.info["events"].items():
            self.assertEqual(m.a.event_direct.SLOT.unpack_from(self.image,m.g.f.TABLE+n*5),
                             (lo&65535,0x53,hi&65535))
            self.assertEqual(self.image[hi],0)
        self.assertEqual(self.image[0x535a00:0x535a06],self.base[0x3c4fdd:0x3c4fe3])
        self.assertEqual(self.image[0x535a3d:0x535a4f],self.base[0x3c4ff2:0x3c5004])
        self.assertEqual(self.image[0x535a50:0x535a69],self.base[0x3c514e:0x3c5167])

    def test_reject_collisions(self):
        for addr in (0x535a00,0x135a01,0x535cbf,0x540b40,0x540b97,0x3c4fdd,0x3c51d0,m.g.f.TABLE+0x8d7*5):
            bad=bytearray(self.base)
            bad[addr]^=1
            with self.assertRaises(ValueError):
                m.compile_event(bad)
        with self.assertRaises(ValueError):
            m.build(self.image)

    @unittest.skipUnless((m.ROOT/"evidence/results.json").exists(),"Needs second chase recordings")
    def test_evidence(self):
        root=m.ROOT/"evidence"
        result=m.verify(root)
        self.assertEqual(result,json.loads((root/"results.json").read_text()))
        self.assertEqual(m.gallery(root,result),(root/"index.html").read_text())
        self.assertEqual(result["routing"],dict(slots=3072,bank53=1932,bank55=391,samples=229379))
        self.assertEqual(result["records"]["cold"]["field"],20220)
        self.assertEqual(result["records"]["cold"]["waits"],[19932,19932])
        self.assertEqual([result["records"][str(i)]["ink"]for i in range(8)],
                         [1214,1267,1231,1006,1218,1460,1181,1242])
        self.assertEqual([int(i)for i,(a,b)in result["pulses"].items()if a!=b],[19929,19930,19931])
        old=m.read(root/"base/0",m.PARENT,"0")
        new=m.read(root/"edit/0",m.SHA,"0")
        for tick,col,bad in ((19929,8,"1"),(19914,5,"535A55"),(20139,1,"8D0")):
            before=new[tick-m.ENTRY][col]
            new[tick-m.ENTRY][col]=bad
            with self.assertRaises(ValueError):
                m.compare(old,new,0,self.info)
            new[tick-m.ENTRY][col]=before
