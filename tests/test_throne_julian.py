"""Use both B59 clocks, the live Julian name and an unchanged earlier script."""
import json
import unittest

from tools import throne_julian as j


class ThroneJulian(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=j.SOURCE.read_bytes() if j.SOURCE.exists() else j.f.build(j.f.SOURCE.read_bytes())
        cls.trial=j.build(cls.base)
        cls.info=j.compile_event(cls.base)

    def test_one_exact_exchange_and_preserved_continuation(self):
        self.assertEqual(self.base[j.START:j.OLD],j.source())
        self.assertEqual(self.trial[j.t.START:j.START],self.base[j.t.START:j.START])
        self.assertEqual(self.trial[0x5555a6:0x5559fa],self.base[j.OLD:j.LIMIT])
        self.assertEqual(self.trial[0x5554e6:0x5554e9],b"\x4a\x00\x24")
        self.assertEqual(self.trial[0x5554d5:0x5554da],bytes.fromhex("4e01502b40"))
        self.assertEqual(self.trial[0x55557b:0x55557e],bytes.fromhex("2b2024"))
        self.assertEqual(self.trial[0x5555a4:0x5555a6],bytes.fromhex("2b18"))
        self.assertEqual(j.f.bitmap(self.trial),self.info["bits"])
        self.assertEqual(len(self.info["bits"]),167)
        self.assertEqual(self.info["bits"][:128],j.f.bitmap(self.base))
        self.assertEqual(self.trial[0x556200:0x556260],self.base[0x556200:0x556260])
        self.assertEqual(self.trial[0x556a00:0x556a17],self.base[0x556a00:0x556a17])

    def test_guards_and_independent_clocks(self):
        restored=bytearray(self.trial)
        for lo,hi in j.AREAS:
            self.assertNotEqual(self.trial[lo:hi],self.base[lo:hi])
            restored[lo:hi]=self.base[lo:hi]
        self.assertEqual(j.a.army.prev.inventory_heading.checksum(restored),self.base)
        with self.assertRaises(ValueError):
            j.build(self.trial)
        with self.assertRaises(ValueError):
            j.moderate(self.base)
        for pos in (j.START,j.OLD-1,j.t.SLOT,0x541a82):
            bad=bytearray(self.base)
            bad[pos]^=1
            with self.assertRaises(ValueError):
                j.compile_event(bad)
        self.assertEqual(j.r.sha(self.trial),j.SHA)
        slow=j.build(j.p.build(self.base))
        self.assertEqual(j.r.sha(slow),j.HASHES["B"])
        self.assertEqual(slow[j.START:],self.trial[j.START:])
        for trial in (self.trial,slow):
            moderate=bytearray(j.moderate(trial))
            self.assertEqual((moderate[0x55557c],moderate[0x5555a5]),(54,36))
            moderate[0x55557c],moderate[0x5555a5]=32,24
            self.assertEqual(j.a.army.prev.inventory_heading.checksum(moderate),trial)

    def test_controller_taps(self):
        for first in "AB":
            for second in "AB":
                keys,shots,_=j.actions(first,second)
                self.assertEqual(keys,j.t.actions()[0])
                self.assertEqual([shots[k]for k in j.stamps(first,second)],["speech"+str(i) for i in range(11)])

    @unittest.skipUnless((j.ROOT/"evidence/results.json").exists(),"Requires private Julian scene")
    def test_controller_and_name_pairs(self):
        root=j.ROOT/"evidence"
        report=j.verify(root,self.base)
        self.assertEqual(report,json.loads((root/"results.json").read_text()))
        self.assertEqual(j.gallery(root,report),(root/"index.html").read_text())
        for mode,run in report.items():
            self.assertEqual(run["routing"],dict(slots=3072,prior=1662,current=167,samples=229379))
            self.assertEqual(run["controller"]["panels"],dict(gap=5,name="Julian",ink=[2212,2197]))
            self.assertEqual((run["controller"]["field"],run["controller"]["boss"]),(23451,6684))
            self.assertEqual(run["controller"]["pause"],[73813+j.OFFSETS[mode],74000])
            self.assertEqual(len(run["edits"]),5)
            self.assertEqual(run["edits"]["WWWWWWWW"]["ink"],[2479,2464])
            rows,_=j.read(root/mode/"trial",mode,j.HASHES[mode])
            rows[73089+j.OFFSETS[mode]-51629][9]="00"*8
            with self.assertRaisesRegex(ValueError,"Julian lookup"):
                j.timing(rows,mode,self.info)

    @unittest.skipUnless((j.r.WORK/"sycamore/guard/test.sfc").exists(),"Requires Sycamore guarded")
    def test_combined_keeps_keyboard(self):
        parent=(j.r.WORK/"sycamore/guard/test.sfc").read_bytes()
        for mode,sha in j.COMBINED.items():
            trial=j.combined(parent,earlier=mode[0],julian=mode[1])
            self.assertEqual(j.r.sha(trial),sha)
            self.assertEqual(trial[0x542300:0x542500],parent[0x542300:0x542500])
            self.assertEqual(trial[0x556a40:0x556b40],parent[0x556a40:0x556b40])
            self.assertEqual(trial[0x556262:0x556264],b"\x00\x6c")
            self.assertEqual(trial[0x556c00:0x556d00],self.info["masks"])
        if (j.ROOT/"BB/results.json").exists():
            self.assertEqual(j.verify_combined(j.ROOT/"BB",parent),json.loads((j.ROOT/"BB/results.json").read_text()))
