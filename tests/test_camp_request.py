"""Preserve the two escort lookups, their timing and earlier relocations."""
from copy import deepcopy
import unittest

from tools import camp_request as camp, harbor_build, latest, regression as r


class CampRequest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = harbor_build.build()
        cls.snapshot = deepcopy(cls.parent[2:])
        cls.trial = camp.build(cls.parent)

    def test_cartridge_and_storage(self):
        rom,image,report,events,rows,bits = self.trial
        self.assertEqual(self.snapshot,self.parent[2:])
        self.assertEqual(r.sha(image),"8cb2341be1fca0c4eca4a49249a6e80c1cf3939e412bdfc273d8ce1b8a9c9d0a")
        self.assertEqual(report["escort_parent"],r.sha(self.parent[1]))
        self.assertEqual((len(rows),report["passages"],len(bits)),(52,108,1313))
        self.assertEqual(report["used"],[8037,7129,8011])
        self.assertEqual(report["by_bank"],{"E1":494,"ED":472,"EF":347})
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        gaps = camp.nxt.free_ranges(image,rows)
        self.assertEqual([(f"{a:06X}",b-a) for a,b in gaps],report["script_gaps"])
        self.assertEqual([b-a for a,b in gaps],[155,1050,13,181,11,1024,1536])
        self.assertEqual(sum(b-a for a,b in gaps),3970)
        for n,a,b in rows:
            if n==0x852:
                self.assertEqual((a,b),(0x2D641A,0x2D6A92))
                self.assertEqual(image[a:b],bytes.fromhex(events["852"]["copy"]))
                self.assertEqual(image[a:0x2D6589],self.parent[1][camp.START:camp.FIRST])
                self.assertEqual(image[camp.STOP:b],self.parent[1][camp.STOP:b])
            else:
                self.assertEqual(image[a:b],self.parent[1][a:b])

    def test_dynamic_calls_and_old_offsets(self):
        image = self.trial[1]
        self.assertEqual(image[camp.prev.HOOK:camp.prev.HOOK+4],bytes.fromhex("5c8038ef"))
        self.assertEqual(image[0x2D660B:0x2D660D],bytes.fromhex("4a06"))
        self.assertEqual(image[0x2D663C:0x2D663F],bytes.fromhex("3b0b2c"))
        event = self.trial[3]["852"]
        self.assertEqual(event["greeting"]["actor"],0xED641F)
        self.assertEqual(event["escort"]["actor"],0xED660D)
        routine = camp.hello.assemble(0xED641F)
        self.assertEqual(image[camp.hello.CODE:camp.hello.CODE+len(routine)],routine)
        for key in ("escort","greeting","podorui","request","place"):
            entry = event[key]
            self.assertTrue(bytes.fromhex(event["copy"])[entry["relative"]:].startswith(bytes.fromhex(entry["body"])))
        self.assertEqual(len({p for p in self.trial[5] if 0xED6589<p<0xED663E}),37)
        original = camp.town.cursor_map(self.parent)["852"]
        moved = camp.cursor_map(self.trial)["852"]
        self.assertEqual({original[p]:q for p,q in moved.items() if 0xED6589<=q<=0xED663E},
                         {0xED660F:0xED6589,0xED6626:0xED65E4,0xED6627:0xED65E5,
                          0xED6628:0xED660B,0xED662F:0xED663C,0xED663E:0xED663E})

    def test_drawing_and_scrolling(self):
        for changed,cart in enumerate((self.parent,self.trial)):
            first = camp.stream(cart,changed,0)
            self.assertEqual(len(first),24)
            if changed:
                self.assertEqual(first.count(("ED65CE","6A92")),3)
            for length in (3,8):
                second = camp.stream(cart,changed,1,length)
                self.assertEqual(len(second),31+length+changed*5)
                self.assertEqual(sum(pc.startswith("7E") for pc,end in second),length+7)

    def test_reject_collisions_and_source_changes(self):
        rom,base,report,*_ = self.parent
        for addr in (camp.CODE,camp.MASKS+511,camp.prev.HOOK,camp.FIRST,camp.STOP):
            image = bytearray(base)
            image[addr] ^= 1
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                camp.script(rom,image,report)


if __name__=="__main__":
    unittest.main()
