"""Pin the end of B59, live names and the transition out of Loanne Palace."""
import json
import unittest

from tools import throne_katarina as k


class ThroneKatarina(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if k.SOURCE.exists():
            cls.base=k.SOURCE.read_bytes()
        else:
            from tools import sycamore
            cls.base=k.s.build(k.j.combined(sycamore.guarded(),earlier="B",julian="B"))
        cls.info=k.compile_event(cls.base)
        cls.trial=k.build(cls.base)

    def test_source_names_and_branch(self):
        self.assertEqual(k.source(),self.base[k.START:k.OLD-4])
        self.assertEqual(self.base[k.t.START:k.START],self.trial[k.t.START:k.START])
        self.assertEqual(self.base[k.OLD:k.LIMIT],self.trial[self.info["resume"]:self.info["limit"]])
        self.assertEqual(tuple(self.info["names"].values()),(7,48,4))
        for pc,slot in self.info["names"].items():
            self.assertEqual(self.trial[pc-2:pc+2],bytes((0x4a,slot,0x4d,0x4d)))
        points=self.info["points"]
        gate=points["branch"]
        self.assertEqual(self.trial[gate:gate+6],bytes.fromhex("3336cc4d2c24"))
        scold=points["scold"]
        self.assertEqual(self.trial[scold-12:scold],bytes.fromhex("4e0150")*4)
        self.assertEqual(self.trial[scold:points["later"]],self.base[0x555718:0x555743])
        end=self.info["resume"]
        self.assertEqual(self.trial[end-4:end],bytes.fromhex("4f0c2b3f"))
        self.assertEqual(k.s.f.bitmap(self.trial),self.info["bits"])
        self.assertEqual(self.info["bits"][:206],k.s.f.bitmap(self.base))
        self.assertEqual(len(self.info["bits"]),265)

    def test_guarded_overlay(self):
        self.assertEqual(k.r.sha(self.trial),k.SHA)
        restored=bytearray(self.trial)
        for lo,hi in k.AREAS:
            self.assertNotEqual(restored[lo:hi],self.base[lo:hi])
            restored[lo:hi]=self.base[lo:hi]
        self.assertEqual(k.a.army.prev.inventory_heading.checksum(restored),self.base)
        self.assertEqual(k.a.event_direct.SLOT.unpack_from(self.trial,k.t.SLOT),(0x5200,0x55,0x5b6f))
        self.assertEqual(self.trial[0x555b6f:0x556000],self.base[0x555b6f:0x556000])
        with self.assertRaisesRegex(ValueError,"Expected signed"):
            k.build(self.trial)
        for addr in (k.START,k.OLD-5,k.t.SLOT,0x541a9c):
            damaged=bytearray(self.base)
            damaged[addr]^=1
            with self.assertRaises(ValueError):
                k.compile_event(damaged)

    def test_short_name_cursor_guard(self):
        row=["73941","B59","04F","","","55650E","5B6F","","0"]
        with self.assertRaisesRegex(ValueError,"Invalid audience cursor"):
            k.bounds([row],self.info["limit"])
        row[5:]=["7ED575","D575","","1"]
        k.bounds([row],self.info["limit"])
        row[5]="7ED576"
        with self.assertRaisesRegex(ValueError,"Invalid audience cursor"):
            k.bounds([row],self.info["limit"])

    def test_other_clocks_and_inputs(self):
        for mode in k.HASHES:
            earlier=bytearray(self.base)
            if mode[0]=="A":
                earlier[0x55545d],earlier[0x5554d9]=56,64
            if mode[1]=="A":
                earlier[0x55557c],earlier[0x5555a5]=32,24
            base=k.a.army.prev.inventory_heading.checksum(earlier)
            self.assertEqual(k.r.sha(base),k.s.HASHES[mode])
            image=k.build(base)
            self.assertEqual(k.r.sha(image),k.HASHES[mode])
            self.assertEqual(image[k.START:],self.trial[k.START:])
            self.assertEqual(image[k.t.START:k.START],base[k.t.START:k.START])
        keys=k.actions()[0]
        old=k.s.actions()[0]
        self.assertEqual(keys[:len(old)],old)
        self.assertEqual([i for i,pad in enumerate(keys,k.a.FIRST) if i>=75100 and pad],
                         [tick+i for tick in k.TAPS for i in range(5)])

    @unittest.skipUnless((k.ROOT/"evidence/results.json").exists(),"Requires private Katarina replays")
    def test_controller_and_edited_cases(self):
        root=k.ROOT/"evidence"
        report=k.verify(root,self.base,self.trial)
        self.assertEqual(json.loads((root/"results.json").read_text()),report)
        self.assertEqual((root/"index.html").read_text(),k.gallery(root,report))
        self.assertEqual(report["routing"],dict(slots=3072,prior=1662,current=265,samples=229379))
        run=report["controller"]
        self.assertEqual((run["boss"],run["field"],run["aligned"]),(6684,24851,1974))
        self.assertEqual(run["ink"],[2406,1354,595,450])
        self.assertEqual(run["control"]["scold"],run["trial"]["scold"])
        self.assertEqual(run["trial"]["pauses"],[[73978,74000],[74038,74200]])
        self.assertEqual(run["route"][-1],[75788,"B69","04B","FCD324"])
        self.assertEqual(len(report["edits"]),12)
        for case in report["edits"].values():
            self.assertEqual(case["ink"][-1],450)
            self.assertEqual(len(case["timing"]["live"]),3)
