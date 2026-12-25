"""Keep the prior B59 scripts, edited names and the two moving speakers aligned."""
import json
import unittest

from tools import throne_sisters as s


class ThroneSisters(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if s.SOURCE.exists():
            cls.base=s.SOURCE.read_bytes()
        else:
            from tools import sycamore
            cls.base=s.j.combined(sycamore.guarded(),earlier="B",julian="B")
        cls.info=s.compile_event(cls.base)
        cls.trial=s.build(cls.base)

    def test_words_and_timers(self):
        self.assertEqual(s.source(),self.base[s.START:s.OLD])
        self.assertEqual(self.base[s.t.START:s.START],self.trial[s.t.START:s.START])
        self.assertEqual(self.base[s.OLD:s.LIMIT],self.trial[self.info["resume"]:self.info["limit"]])
        self.assertEqual(tuple(self.info["names"].values()),(1,6,2))
        for pc,slot in self.info["names"].items():
            self.assertEqual(self.trial[pc-2:pc+2],bytes((0x4a,slot))*2)
        self.assertEqual(self.trial[0x555620:0x555631],bytes.fromhex("4e0150")*5+b"\x2b\x3e")
        self.assertEqual(self.trial[0x555699:0x55569b],b"\x2b\x40")
        self.assertEqual(s.f.bitmap(self.trial),self.info["bits"])
        self.assertEqual(self.info["bits"][:167],s.f.bitmap(self.base))
        self.assertEqual(len(self.info["bits"]),206)

    def test_guarded_overlay(self):
        self.assertEqual(s.r.sha(self.trial),s.SHA)
        restored=bytearray(self.trial)
        for lo,hi in s.AREAS:
            self.assertNotEqual(restored[lo:hi],self.base[lo:hi])
            restored[lo:hi]=self.base[lo:hi]
        self.assertEqual(s.a.army.prev.inventory_heading.checksum(restored),self.base)
        self.assertEqual(self.trial[0x556a40:0x556d00],self.base[0x556a40:0x556d00])
        self.assertEqual(self.trial[0x542300:0x542500],self.base[0x542300:0x542500])
        self.assertEqual(s.a.event_direct.SLOT.unpack_from(self.trial,s.t.SLOT),(0x5200,0x55,0x5a90))
        with self.assertRaisesRegex(ValueError,"Expected guarded"):
            s.build(self.trial)
        for addr in (s.START,s.OLD-2,s.t.SLOT,0x541a9c):
            damaged=bytearray(self.base)
            damaged[addr]^=1
            with self.assertRaises(ValueError):
                s.compile_event(damaged)

    def test_alternative_clocks(self):
        for mode in ("AA","AB","BA","BB"):
            earlier=bytearray(self.base)
            if mode[0]=="A":
                earlier[0x55545d],earlier[0x5554d9]=56,64
            if mode[1]=="A":
                earlier[0x55557c],earlier[0x5555a5]=32,24
            base=s.a.army.prev.inventory_heading.checksum(earlier)
            self.assertEqual(s.r.sha(base),s.j.COMBINED[mode])
            image=s.build(base)
            self.assertEqual(s.r.sha(image),s.HASHES[mode])
            self.assertEqual(image[s.START:],self.trial[s.START:])
            self.assertEqual(image[s.t.START:s.START],base[s.t.START:s.START])
        self.assertEqual(s.actions()[0],s.j.actions("B","B")[0])

    @unittest.skipUnless((s.ROOT/"evidence/results.json").exists(),"Requires private sister replays")
    def test_paired_controller_and_assisted_cases(self):
        root=s.ROOT/"evidence"
        report=s.verify(root,self.base,self.trial)
        self.assertEqual(json.loads((root/"results.json").read_text()),report)
        self.assertEqual((root/"index.html").read_text(),s.gallery(root,report))
        self.assertEqual(report["routing"],dict(slots=3072,prior=1662,current=206,samples=229379))
        run=report["controller"]
        self.assertEqual((run["boss"],run["field"],run["aligned"]),(6684,23451,1373))
        self.assertEqual(run["control"]["holds"],run["trial"]["holds"])
        self.assertEqual(run["pause"],[73977,74000])
        self.assertEqual([v["ink"] for v in run["panels"]],[1878,1291])
        self.assertEqual(len(report["edits"]),18)
        for label,case in report["edits"].items():
            self.assertEqual([q["gaps"] for q in case["panels"]],[[5,5],[5]])
            self.assertEqual(len(case["names"]),4 if len(label.split("-")[1])<=2 else 3)
            self.assertEqual(case["panels"][1]["upper"],64 if label in ("edit1-WWWWWWWW","edit6-WWWWWWWW") else 72)
        rows,_=s.read(root/"trial",s.SHA)
        rows[73501-51629][5]="555621"
        with self.assertRaisesRegex(ValueError,"Bad timing skip"):
            s.exchange(rows,self.info)
