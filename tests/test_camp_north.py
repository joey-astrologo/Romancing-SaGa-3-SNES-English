"""Regression checks for Mikhail’s warning and all three live names."""
from copy import deepcopy
import unittest

from tools import camp_north as camp, latest, regression as r, summit_build


class CampNorth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = summit_build.build()
        cls.snapshot = deepcopy(cls.parent[2:])
        cls.trial = camp.build(cls.parent)

    def test_image_and_storage(self):
        rom,image,report,events,rows,bits = self.trial
        self.assertEqual(self.snapshot,self.parent[2:])
        self.assertEqual(r.sha(image),"3a8c7ffc715f45e2b5e79e25866123cd9bf853445f5959defc188c02d1ec7b54")
        self.assertEqual(report["north_parent"],r.sha(self.parent[1]))
        self.assertEqual((len(rows),report["passages"],len(bits)),(52,109,1373))
        self.assertEqual(report["used"],[8037,7373,8011])
        self.assertEqual(report["by_bank"],{"E1":494,"ED":532,"EF":347})
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        gaps = camp.nxt.free_ranges(image,rows)
        self.assertEqual([(f"{a:06X}",b-a) for a,b in gaps],report["script_gaps"])
        self.assertEqual([b-a for a,b in gaps],[155,806,13,181,11,1024,1536])
        self.assertEqual(sum(b-a for a,b in gaps),3726)
        for n,a,b in rows:
            if n==0x852:
                self.assertEqual((a,b),(0x2D6326,0x2D6A92))
                self.assertEqual(image[a:b],bytes.fromhex(events["852"]["copy"]))
                self.assertEqual(image[a:0x2D6450],self.parent[1][camp.START:camp.FIRST])
                self.assertEqual(image[camp.STOP:b],self.parent[1][camp.STOP:b])
            else:
                self.assertEqual(image[a:b],self.parent[1][a:b])

    def test_names_and_adjacent_edits(self):
        image = self.trial[1]
        self.assertEqual(image[camp.prev.HOOK:camp.prev.HOOK+4],bytes.fromhex("5cc094ed"))
        self.assertEqual(image[0x2D6491:0x2D6493],bytes.fromhex("3b08"))
        self.assertEqual(image[0x2D649B:0x2D649D],bytes.fromhex("4a30"))
        self.assertEqual(image[0x2D64E3:0x2D64E8],bytes.fromhex("4a064e01e8"))
        self.assertEqual(image[0x2D6587:0x2D658A],bytes.fromhex("2b0a24"))
        event = self.trial[3]["852"]
        self.assertEqual(event["greeting"]["actor"],0xED632B)
        self.assertEqual(event["north"]["actor"],0xED64E5)
        routine = camp.hello.assemble(0xED632B)
        self.assertEqual(image[camp.hello.CODE:camp.hello.CODE+len(routine)],routine)
        for key in ("north","escort","greeting","podorui","request","place"):
            entry = event[key]
            self.assertTrue(bytes.fromhex(event["copy"])[entry["relative"]:].startswith(bytes.fromhex(entry["body"])))
        self.assertEqual(len({p for p in self.trial[5] if 0xED6450<p<0xED6587}),60)
        original = camp.escort.cursor_map(self.parent)["852"]
        moved = camp.cursor_map(self.trial)["852"]
        self.assertEqual({original[p]:q for p,q in moved.items() if 0xED6450<=q<0xED6589},
                         {0xED6544:0xED6450,0xED6547:0xED6491,0xED6559:0xED6499,0xED655A:0xED649A,
                          0xED655B:0xED649B,0xED657E:0xED6537,0xED657F:0xED6538,0xED6587:0xED6587})

    def test_timing_and_name_branches(self):
        for changed,cart in enumerate((self.parent,self.trial)):
            self.assertEqual(len(camp.stream(cart,changed,0)),23)
            self.assertEqual(len(camp.stream(cart,changed,2))+2*cart[1][camp.STOP-1]+3,45)
        self.assertEqual(len(camp.stream(self.parent,False,1)),39)
        for case,length in (("default",3),("renamed",3),("custom",8)):
            second = camp.stream(self.trial,True,1,case)
            self.assertEqual(len(second),48+length)
            self.assertEqual(sum(pc.startswith("7E") for pc,end in second),7+length)
            self.assertIn(("ED64E5" if case=="default" else "ED64E7","6A92"),second)

    def test_reject_changes(self):
        rom,base,report,*_ = self.parent
        for addr in (camp.CODE,camp.MASKS+575,camp.prev.HOOK,camp.FIRST,camp.STOP-1,0x21587B):
            image = bytearray(base)
            image[addr] ^= 1
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                camp.script(rom,image,report)


if __name__=="__main__":
    unittest.main()
