"""Protect the greeting dispatch, name fallback and prior script allocations."""
from copy import deepcopy
import unittest

from tools import atlas_build, camp_advance as greeting, latest, regression as r


class CampAdvance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = atlas_build.build()
        cls.snapshot = deepcopy(cls.parent[2:])
        cls.trial = greeting.build(cls.parent)

    def test_cartridge_and_gaps(self):
        rom,image,report,events,rows,bits = self.trial
        self.assertEqual(self.snapshot,self.parent[2:])
        self.assertEqual(r.sha(image),"c08f8482dc98e61ca1a0c9d58fccdf7c295d995b5d7fde455d82d4e79b55e1c3")
        self.assertEqual((len(rows),report["passages"],len(bits)),(52,105,1264))
        self.assertEqual(report["used"],[8037,6934,8011])
        self.assertEqual(report["by_bank"],{"E1":494,"ED":423,"EF":347})
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        self.assertEqual(report["greeting_parent"],r.sha(self.parent[1]))
        gaps = greeting.nxt.free_ranges(image,rows)
        self.assertEqual([(f"{a:06X}",b-a) for a,b in gaps],report["script_gaps"])
        self.assertEqual([b-a for a,b in gaps],[155,1245,13,181,11,1024,1536])
        self.assertEqual(sum(b-a for a,b in gaps),4165)
        self.assertEqual(image[greeting.prev.HOOK:greeting.prev.HOOK+4],bytes.fromhex("5c5058e1"))
        self.assertEqual(image[greeting.MASKS:greeting.MASKS+192],
                         greeting.name_window.default_masks("Monika,",greeting.batch.FONT,3))
        for n,a,b in rows:
            if n==0x852:
                self.assertEqual((a,b),(0x2D64DD,0x2D6A92))
                self.assertEqual(image[a:b],bytes.fromhex(events["852"]["copy"]))
                self.assertEqual(image[greeting.STOP:b],self.parent[1][greeting.STOP:b])
            else:
                self.assertEqual(image[a:b],self.parent[1][a:b])

    def test_greeting_timing_and_special_edits(self):
        old,new = (cart[3]["852"] for cart in (self.parent,self.trial))
        event = new["greeting"]
        body = bytes.fromhex(event["body"])
        self.assertEqual(bytes.fromhex(new["copy"])[event["relative"]:][:len(body)],body)
        self.assertEqual((event["actor"],event["growth"]),(0xED64E2,66))
        self.assertEqual(body[:9],bytes.fromhex("4f1d294a064e01e824"))
        self.assertTrue(body.endswith(greeting.prev.SKIP*13))
        self.assertEqual(len(list(greeting.return_check.dispatches(body[8:]))),25)
        self.assertTrue(self.parent[5]<self.trial[5])
        self.assertEqual(len(self.trial[5]-self.parent[5]),11)
        def offsets(e):
            return [item["relative"] for item in
                    (*e["passages"],e["place"],*e["challenge"],e["request"]) if "relative" in item]
        self.assertEqual([v+66 for v in offsets(old)],offsets(new))
        m = greeting.positions(self.parent,self.trial)
        self.assertEqual(len(m),29)
        self.assertEqual((m["ED6522"],m["ED6524"],m["ED6525"]),("ED64E0","ED64E2","ED64E5"))
        self.assertNotIn("ED6540",m)

    def test_reject_changed_scene_or_occupied_space(self):
        rom,base,report,*_ = self.parent
        for addr in (greeting.CODE,greeting.MASKS+191,greeting.prev.HOOK,greeting.START,greeting.STOP):
            image = bytearray(base)
            image[addr] ^= 1
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                greeting.script(rom,image,report)

    def test_guard_specific_return(self):
        spelling = "A49788"
        log = [(7865,"request-buffer","actor 7ED56D D570 01 ED64E2 6A92 "+spelling)]
        for j in range(3):
            log += [(7865+j,"request-native",
                    f"actor {0x7ED56E+j:06X} D570 01 ED64E4 6A92 "+spelling)]*15
        log.append((7869,"request-return","actor ED64E4 6A92 00 ED64E4 6A92 "+spelling))
        greeting.verify_name(log,"renamed",True)
        for bad in (log[:-1],[(t,k,v.replace("ED64E4","ED64E2")) for t,k,v in log]):
            with self.assertRaisesRegex(ValueError,"name dispatch"):
                greeting.verify_name(bad,"renamed",True)


if __name__=="__main__":
    unittest.main()
