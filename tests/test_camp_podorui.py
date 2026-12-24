"""Check the shared camp window, timing, address guards and script growth."""
from copy import deepcopy
import unittest

from tools import camp_podorui as town, latest, relay_build, regression as r


class CampPodorui(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = relay_build.build()
        cls.snapshot = deepcopy(cls.parent[2:])
        cls.trial = town.build(cls.parent)

    def test_cartridge(self):
        rom,image,report,events,rows,bits = self.trial
        self.assertEqual(self.snapshot,self.parent[2:])
        self.assertEqual(r.sha(image),"b389b4c5c51868b4550f8c514d3c7c0085060f50f7116dc0ccee7e3aedfd6895")
        self.assertEqual((len(rows),report["passages"],len(bits)),(52,107,1276))
        self.assertEqual(report["used"],[8037,6995,8011])
        self.assertEqual(report["by_bank"],{"E1":494,"ED":435,"EF":347})
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        self.assertEqual(report["podorui_parent"],r.sha(self.parent[1]))
        gaps = town.nxt.free_ranges(image,rows)
        self.assertEqual([(f"{a:06X}",b-a) for a,b in gaps],report["script_gaps"])
        self.assertEqual([b-a for a,b in gaps],[155,1184,13,181,11,1024,1536])
        self.assertEqual(sum(b-a for a,b in gaps),4104)
        for n,a,b in rows:
            if n==0x852:
                self.assertEqual((a,b),(0x2D64A0,0x2D6A92))
                self.assertEqual(image[a:b],bytes.fromhex(events["852"]["copy"]))
                self.assertEqual(image[a:0x2D6647],self.parent[1][town.START:town.FIRST])
                self.assertEqual(image[town.STOP:b],self.parent[1][town.STOP:b])
            else:
                self.assertEqual(image[a:b],self.parent[1][a:b])

    def test_live_lookup_and_greeting(self):
        image = self.trial[1]
        self.assertEqual(image[town.prev.HOOK:town.prev.HOOK+4],bytes.fromhex("5cc0c3ed"))
        self.assertEqual(image[town.MASKS:town.MASKS+320],
                         town.name_window.default_masks("Podorui?",town.batch.FONT,5))
        self.assertEqual(image[town.MASKS+192:town.MASKS+320],bytes(128))
        speech = self.trial[3]["852"]
        call = speech["podorui"]
        self.assertEqual((call["lines"],call["resume"],call["growth"]),([60958,60962],0xED6649,61))
        self.assertEqual(speech["greeting"]["actor"],0xED64A5)
        routine = town.hello.assemble(0xED64A5)
        self.assertEqual(image[town.hello.CODE:town.hello.CODE+len(routine)],routine)
        body = bytes.fromhex(call["body"])
        self.assertEqual(body[:11],bytes.fromhex("3b0b 4e0150 4e0150 2b10 24"))
        self.assertEqual(body[-18:],town.prev.SKIP*6)
        self.assertEqual(len(list(town.return_check.dispatches(body[10:]))),20)
        self.assertEqual(len({p for p in self.trial[5] if 0xED6647<p<=0xED669D}),12)
        old = self.parent[3]["852"]
        for key in ("place","request"):
            self.assertEqual(speech[key]["relative"],old[key]["relative"]+61)
        for key in ("podorui","greeting","request","place"):
            entry = speech[key]
            self.assertTrue(bytes.fromhex(speech["copy"])[entry["relative"]:].startswith(bytes.fromhex(entry["body"])))

    def test_cursor_and_title_schedule(self):
        m = town.positions(self.parent,self.trial)
        self.assertEqual(len(m),445)
        self.assertEqual((m["ED64DD"],m["ED64E2"],m["ED6684"]),("ED64A0","ED64A5","ED6647"))
        self.assertEqual((m["ED6688"],m["ED668A"]),("ED664F","ED6651"))
        self.assertEqual((m["ED6693"],m["ED6695"],m["ED669C"]),("ED6675","ED6687","ED669A"))
        self.assertNotIn("ED669D",m)
        old = ["10483 pop 852 7ED571 D571 01 ED6695 6A92 00 00 01 0309 0200 00".split()]
        new = ["10483 step 852 ED6682 6A92 00 ED6649 6A92 00 00 01 0309 0203 0E".split()]
        town.verify_calls(old,new,m)
        new[0][0] = "10484"
        with self.assertRaisesRegex(ValueError,"interpreter state"):
            town.verify_calls(old,new,m)

    def test_reject_source_or_space_changes(self):
        rom,base,report,*_ = self.parent
        for addr in (town.CODE,town.MASKS+319,town.prev.HOOK,town.FIRST,town.STOP):
            image = bytearray(base)
            image[addr] ^= 1
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                town.script(rom,image,report)


if __name__=="__main__":
    unittest.main()
