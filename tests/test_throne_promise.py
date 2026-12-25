"""Check the live Mikhail, Masquerade, natural cell exit and isolated taps."""
import json
import unittest

from tools import throne_promise as p


class ThronePromise(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=p.SOURCE.read_bytes()if p.SOURCE.exists()else p.x.build(p.x.SOURCE.read_bytes())
        cls.info=p.compile_event(cls.base)
        cls.image=p.build(cls.base)

    def test_words_and_boundaries(self):
        self.assertEqual(p.source(),(self.base[0x3cd665:0x3cd673],self.base[0x3cd5fd:0x3cd62a]))
        self.assertEqual(self.info["returns"],[0x5377b2,0x537842])
        self.assertEqual(self.info["stops"],[0x5377f9,0x53781a,0x537846])
        self.assertEqual(self.info["events"],{0xb67:(0x5377b0,0x5377fb),0xb64:(0x5377fb,0x537849)})
        for n,(start,limit) in self.info["events"].items():
            self.assertEqual(p.a.event_direct.SLOT.unpack_from(self.image,p.f.TABLE+n*5),
                             (start&65535,0x53,limit&65535))
        self.assertEqual([self.image[v-2:v]for v in self.info["returns"]],[b"\x4a\x05",b"\x3a\x10"])
        self.assertEqual(self.image[0x5377f9:0x5377fb],b"\x2c\x2a")
        self.assertEqual(self.image[0x537846:0x537849],b"\x2c\x2a\x2a")
        self.assertEqual(self.info["bits"][:1722],p.x.markers(self.base))
        self.assertEqual(self.info["bits"],p.x.markers(self.image))
        self.assertEqual(len(self.info["bits"]),1752)
        self.assertEqual(p.f.k.s.f.bitmap(self.base),p.f.k.s.f.bitmap(self.image))
        self.assertEqual(self.image[0x537900:0x537a00]+self.image[0x537e80:0x538000],self.info["masks"])
        self.assertEqual(self.image[0x5377b0:0x537849],self.info["script"])

    def test_overlay_and_guards(self):
        self.assertEqual(p.r.sha(self.image),p.SHA)
        restored=bytearray(self.image)
        for lo,hi in p.AREAS:
            self.assertNotEqual(restored[lo:hi],self.base[lo:hi])
            restored[lo:hi]=self.base[lo:hi]
        self.assertEqual(p.a.army.prev.inventory_heading.checksum(restored),self.base)
        for address in (p.SLOT,p.ANSWER,0x555d85,0x3cd665,0x3cd5fd,0x540ef6):
            broken=bytearray(self.base)
            broken[address]^=1
            with self.assertRaises(ValueError):
                p.compile_event(broken)
        with self.assertRaisesRegex(ValueError,"Expected exile"):
            p.build(self.image)
        self.assertEqual(self.base[0x537680:0x5377af],self.image[0x537680:0x5377af])
        self.assertEqual(self.base[0x557b00:0x557bd0],self.image[0x557b00:0x557bd0])
        self.assertEqual(self.image[0x537a2e:0x537a32],bytes.fromhex("4cc07aea"))
        self.assertEqual(self.image[0x550087:0x55008b],bytes.fromhex("5c407b53"))

    def test_pressure_diagnostic(self):
        image=p.delayed(self.base)
        self.assertEqual(p.r.sha(image),p.TIMED)
        self.assertNotEqual(image,self.image)
        self.assertEqual(image[0x53781a:0x537835],bytes.fromhex("4e0150")*9)
        self.assertEqual(image[0x537861:0x537876],bytes.fromhex("4e0150")*7)
        old=p.a.CORE.button
        self.assertEqual([p.keys(t,old)for t in (11001,11016,11017,11124,17100,17130,17160,17190,17220)],
                         [p.a.CORE.LEFT]*2+[p.a.CORE.DOWN]*2+[None,p.a.CORE.A,p.a.CORE.A,None,p.a.CORE.A])
        for mode,first,last,taps in (("single",17190,17300,[17190]),("gate",17900,18240,[18150]),
                                     ("rapid",18000,18240,[18000,18030,18060])):
            self.assertEqual([t for t in range(first,last)if p.pressure(mode,t,old)==p.a.CORE.A and
                              p.pressure(mode,t-1,old) is None],taps)

    @unittest.skipUnless((p.ROOT/"sample/results.json").exists(),"Requires private palace captures")
    def test_natural_and_assisted_routes(self):
        root=p.ROOT/"sample"
        result=p.verify(root,self.base,self.image)
        self.assertEqual(result,json.loads((root/"results.json").read_text()))
        self.assertEqual(p.gallery(root,result),(root/"index.html").read_text())
        self.assertEqual(result["controller"],dict(field=24851,boss=6684,pictures=54))
        self.assertEqual(result["routing"],dict(slots=3072,bank53=1752,bank55=391,samples=229379))
        self.assertEqual(result["katarina"]["field"],18070)
        self.assertEqual(result["katarina"]["trial"]["waits"],[[17107,17130],[17145,17160],[17179,17220]])
        self.assertEqual(result["edges"]["rapid"],[18079,18049])
        self.assertEqual(result["edges"]["gate"],[18169,18169])
        self.assertEqual(len(result["edits"]),12)
        for name,entry in result["branches"].items():
            self.assertEqual(entry["trial"]["depth"],3 if name=="B60-nested"else 2)
            self.assertEqual(entry["control"]["next"],entry["trial"]["next"])
            self.assertEqual(entry["ink"],[1225,463,1459])
        for stamp,field,value in ((78213,9,"552129ed"),(78711,8,"1"),(78700,5,"537819"),(78212,6,"77FC")):
            rows=p.h.read(root/"B60-nested-trial",p.SHA,"B60-nested",stamps=p.STAMPS)
            rows[stamp-p.t.ENTRY][field]=value
            with self.assertRaises(ValueError):
                p.speech(rows,"B60-nested",self.info)
