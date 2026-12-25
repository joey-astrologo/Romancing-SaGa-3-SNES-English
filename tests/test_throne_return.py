"""Pin the B59 speech, the live roster and all prior dispatch targets."""
import json
import unittest

from tools import throne_return as t


class ThroneReturn(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.SOURCE.read_bytes() if t.SOURCE.exists() else t.lp.build(t.lp.laurel.build())
        cls.trial=t.build(cls.base)
        cls.info=t.compile_event(cls.base)

    def test_only_reserved_ranges(self):
        self.assertEqual(t.r.sha(self.trial),t.SHA)
        for image in (self.trial,self.base[:-1],self.base[:t.SLOT]+b"x"+self.base[t.SLOT+1:]):
            with self.assertRaisesRegex(ValueError,"Expected Laurel throne"):
                t.build(image)
        restored=bytearray(self.trial)
        for lo,hi in t.AREAS:
            self.assertNotEqual(self.base[lo:hi],self.trial[lo:hi])
            restored[lo:hi]=self.base[lo:hi]
        self.assertEqual(t.a.army.prev.inventory_heading.checksum(restored),self.base)
        self.assertEqual(t.a.event_direct.SLOT.unpack_from(self.trial,t.SLOT),(0x5200,0x55,0x58bc))
        self.assertFalse(any(self.base[0x541000:0x542000]))

    def test_text_and_live_roster(self):
        info=self.info
        self.assertEqual(t.source(),self.base[0x43602b:0x43608e])
        self.assertEqual(self.trial[t.START:t.START+0x2b],self.base[0x436000:0x43602b])
        self.assertEqual(self.trial[info["resume"]:info["limit"]],self.base[0x43608e:0x4365cb])
        self.assertEqual(info["waits"],[0x5552f4,0x55537e])
        self.assertEqual([self.trial[k]for k in info["waits"]],[0x2c,0x2c])
        self.assertEqual(tuple(info["names"].values()),(4,3,0,1,2))
        for pc,slot in info["names"].items():
            self.assertEqual(self.trial[pc-2:pc],bytes([0x4a,slot]))
            if slot==2:
                self.assertEqual(self.trial[pc:pc+2],b"\x4a\x02")
                pc+=5
            self.assertEqual(self.trial[pc:pc+2],b"\x2b\x10")
        self.assertEqual((len(info["masks"]),len(info["table"])),(1152,72))
        for addr in (0x436050,0x4365ca,0x2df800+0xf2//8):
            damaged=bytearray(self.base)
            damaged[addr]^=1
            with self.assertRaises(ValueError):
                t.compile_event(damaged)

    def test_thomas_and_new_bits(self):
        bits=[0x550000+8*i+j for i,b in enumerate(self.trial[0x541000:0x542000]) for j in range(8) if b&(1<<j)]
        self.assertEqual(bits,self.info["bits"])
        self.assertEqual(len(bits),77)
        existing=[i for i in range(0x5cb) if self.base[0x2df800+i//8]&(1<<(i%8))]
        self.assertEqual(len(existing),12)
        self.assertEqual(bits[-12:],[self.info["resume"]+i-0x8e for i in existing])

    def test_controller_schedule(self):
        keys,shots,_=t.actions()
        first=t.ENTRY+1-t.a.FIRST
        self.assertEqual(keys[:first],t.palace(True)[0][:first])
        self.assertEqual([i+t.a.FIRST for i,k in enumerate(keys) if i>=first and k is not None],
                         [start+j for start in t.TAPS for j in range(5)])
        self.assertEqual(max(shots),t.END)

    @unittest.skipUnless((t.ROOT/"evidence/results.json").exists(),"Requires private B59 recordings")
    def test_controller_and_edited_proofs(self):
        root=t.ROOT/"evidence"
        report=t.verify(root,self.base,self.trial)
        self.assertEqual(report,json.loads((root/"results.json").read_text()))
        self.assertEqual(t.gallery(root,report),(root/"index.html").read_text())
        self.assertEqual(report["routing"],dict(slots=3072,prior=1662,current=77,samples=229379))
        self.assertEqual(report["campaign"]["panels"],[2771,2202,1651,1123,703,762,1807])
        self.assertEqual(report["campaign"]["matched_tail"],2509)
        self.assertEqual(len(report["edits"]),9)
        self.assertEqual(report["edits"]["edit2-W"]["live"][-2:],[72411,72414])
        self.assertEqual(len(report["edits"]["edit2-WWWWWWWW"]["live"]),5)
        rows,_=t.read(root/"trial",t.SHA)
        rows[72235-51629][9]="00"*8
        with self.assertRaisesRegex(ValueError,"Bad name lookup"):
            t.speech(rows,self.info)
