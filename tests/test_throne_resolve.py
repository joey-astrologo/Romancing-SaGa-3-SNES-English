"""Guard the Steam text, two native timers and real Princess Guard call."""
import json
import unittest

from tools import throne_resolve as q


class ThroneResolve(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=q.SOURCE.read_bytes() if q.SOURCE.exists()else q.cp.images()[1]
        cls.info=q.compile_event(cls.base)
        cls.image=q.build(cls.base)

    def test_sources_and_silence(self):
        for event,original in q.source().items():
            lo,hi=q.NATIVE[event]
            self.assertEqual(original,self.base[lo:hi])
        self.assertEqual(self.info["events"],{0xb6c:(0x536ba0,0x536c59),0xb65:(0x536c59,0x536ca3),
                                              0xb6d:(0x536ca3,0x536d1c)})
        for n,(lo,hi)in self.info["events"].items():
            self.assertEqual(q.a.event_direct.SLOT.unpack_from(self.image,q.f.TABLE+n*5),
                             (lo&65535,0x53,hi&65535))
        self.assertEqual(self.info["timers"],[0x536c60,0x536c77])
        self.assertEqual(self.image[0x536c5e:0x536c77],b"\x2b\x40"+bytes.fromhex("4e0150")*7+b"\x2b\x20")
        self.assertEqual(self.image[0x536c4e:0x536c50],b"\x3a\x10")
        self.assertEqual(self.image[0x536d14:0x536d1c],q.source()[0xb6d][-8:])
        self.assertEqual([self.image[pc]for pc in self.info["stops"]],[0x2c]*4)
        self.assertEqual(self.image[0x536e00:0x536f80],self.info["masks"])
        self.assertEqual(len(self.info["marks"]),71)
        self.assertEqual(q.p.x.markers(self.image),sorted(q.p.x.markers(self.base)+self.info["marks"]))

    def test_mirror_and_nested_guard(self):
        self.assertEqual(q.r.sha(self.image),q.SHA)
        restored=bytearray(self.image)
        for lo,hi in q.AREAS:
            self.assertNotEqual(restored[lo:hi],self.base[lo:hi])
            restored[lo:hi]=self.base[lo:hi]
        self.assertEqual(q.a.army.prev.inventory_heading.checksum(restored),self.base)
        for address in (q.START,0x136ba0,0x536fff,0x3cd741,0x3cd77a,0x3cd62a,q.f.TABLE+0xb65*5,
                        0x555d85,0x540d74):
            broken=bytearray(self.base)
            broken[address]^=1
            with self.assertRaises(ValueError):
                q.compile_event(broken)
        with self.assertRaisesRegex(ValueError,"Expected restored"):
            q.build(self.image)

    @unittest.skipUnless((q.ROOT/"evidence/results.json").exists(),"Needs private resolve evidence")
    def test_controls_and_interview(self):
        root=q.ROOT/"evidence"
        report=q.verify(root,self.base,self.image)
        self.assertEqual(report,json.loads((root/"results.json").read_text()))
        self.assertEqual(q.gallery(root,report),(root/"index.html").read_text())
        self.assertEqual(report["controller"],dict(field=24851,boss=6684,pictures=54))
        self.assertEqual(report["routing"],dict(slots=3072,bank53=1823,bank55=391,samples=229379))
        self.assertEqual(report["katarina"]["field"],18940)
        self.assertEqual(report["katarina"]["ink"],[1667,2443,2481,3014,2752])
        self.assertEqual(report["katarina"]["trial"]["timers"],[[17557,17686],[17695,17760]])
        for route,v in report["branches"].items():
            self.assertEqual(v["trial"]["depth"],3 if route=="B60-nested"else 2)
            self.assertEqual(v["trial"]["timers"],v["control"]["timers"])
            self.assertEqual(v["ink"],[1667,2443,3014,2752])
            if route!="B60-nested":
                self.assertEqual(v["interview"],80655+int(route=="B61"))
        for tick,col,text in ((79077,9,"8791a996"),(79437,5,"536C61"),(80009,1,"B6E")):
            rows=q.h.read(root/"B60-nested-trial",q.SHA,"B60-nested",stamps=q.STAMPS)
            rows[tick-q.t.ENTRY][col]=text
            with self.assertRaises(ValueError):
                q.speech(rows,"B60-nested",self.info)

    @unittest.skipUnless((q.JOINED/"results.json").exists(),"Needs private Dogwood evidence")
    def test_joined(self):
        report=q.verify_joined()
        self.assertEqual(report,json.loads((q.JOINED/"results.json").read_text()))
        self.assertEqual(q.gallery(q.JOINED,report),(q.JOINED/"index.html").read_text())
        self.assertEqual(report["restored"],dict(field=24851,boss=6684,pictures=54,katarina=18070))
