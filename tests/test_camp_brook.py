"""Regression checks for the warning and question."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import camp_brook as camp, latest, regression as r, vale_build


class CampBrook(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = vale_build.build()
        cls.snapshot = deepcopy(cls.parent[2:])
        cls.trial = camp.build(cls.parent)

    def test_image_and_storage(self):
        rom,image,report,events,rows,bits = self.trial
        self.assertEqual(self.snapshot,self.parent[2:])
        self.assertEqual(r.sha(image),"804d8e06da81d679087a4dbdd8b6477e9291cc152214b15cd953f64f89245970")
        self.assertEqual(report["brook_parent"],r.sha(self.parent[1]))
        self.assertEqual((len(rows),report["passages"],len(bits)),(52,111,1423))
        self.assertEqual(report["used"],[8037,7565,8011])
        self.assertEqual(report["by_bank"],{"E1":494,"ED":582,"EF":347})
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        gaps = camp.nxt.free_ranges(image,rows)
        self.assertEqual([(f"{a:06X}",b-a) for a,b in gaps],report["script_gaps"])
        self.assertEqual([b-a for a,b in gaps],[155,614,13,181,11,1024,1536])
        self.assertEqual(sum(b-a for a,b in gaps),3534)
        for n,a,b in rows:
            if n==0x852:
                self.assertEqual((a,b),(0x2D6266,0x2D6A92))
                self.assertEqual(image[a:b],bytes.fromhex(events["852"]["copy"]))
                self.assertEqual(image[a:0x2D62CB],self.parent[1][camp.START:camp.FIRST])
                self.assertEqual(image[camp.STOP:b],self.parent[1][camp.STOP:b])
            else:
                self.assertEqual(image[a:b],self.parent[1][a:b])

    def test_names_and_adjacent_edits(self):
        image = self.trial[1]
        self.assertEqual(image[camp.prev.HOOK:camp.prev.HOOK+4],bytes.fromhex("5c80c5ed"))

        self.assertEqual(image[0x2D633E:0x2D6365],self.parent[1][camp.WAIT:camp.QUESTION])
        masks = b"".join(camp.name_window.default_masks(camp.TEXT[i],camp.batch.FONT,12)[:n*64]
                         for i,n in enumerate((3,7)))
        self.assertEqual(image[camp.MASKS:camp.MASKS+512]+image[camp.TITLE:camp.TITLE+128],masks)
        event = self.trial[3]["852"]
        self.assertEqual(tuple(event["brook"]["resumes"]),camp.RETURNS[1])
        self.assertEqual(event["brook"]["clause"],60876)
        self.assertEqual(event["greeting"]["actor"],0xED626B)
        self.assertEqual(event["vale"]["place"],0xED63EB)
        routine = camp.hello.assemble(0xED626B)
        self.assertEqual(image[camp.hello.CODE:camp.hello.CODE+len(routine)],routine)
        for key in ("brook","vale","north","escort","greeting","podorui","request","place"):
            entry = event[key]
            self.assertTrue(bytes.fromhex(event["copy"])[entry["relative"]:].startswith(bytes.fromhex(entry["body"])))
        self.assertEqual(len({p for p in self.trial[5] if 0xED62CB<p<0xED633E}),23)
        self.assertEqual(len({p for p in self.trial[5] if 0xED6365<p<0xED638C}),8)
        moved = camp.cursor_map(self.trial)["852"]
        for old,new in ((0xFC2541,0xED62CB),(0xFC2543,0xED62CD),(0xFC2551,0xED62FE),
                        (0xFC255C,0xED633E),(0xFC2583,0xED6365),(0xFC258C,0xED638C)):
            self.assertEqual(moved[old],new)

    def test_timing_and_lookups(self):
        for changed,cart in enumerate((self.parent,self.trial)):
            sequence = camp.stream(cart,changed)
            self.assertEqual(len(sequence),33+8*changed)
            self.assertEqual(len(camp.stream(cart,changed,True)),8)
            self.assertEqual([x[-2:] for x,y in sequence if x.startswith("7E")],
                             "6D 6E 70 71 6D 6E 6F 70 71 72 6D 6F 71".split())
        self.assertEqual([camp.latin.compose(x,camp.batch.FONT)[1] for x in camp.TEXT],[192,180,134,127])
        for pc in camp.RETURNS[1]:
            altered = bytearray(self.trial[1])
            altered[pc-camp.mb.BUS-1] ^= 1
            with self.subTest(pc=hex(pc)),self.assertRaisesRegex(ValueError,"Changed lookup"):
                camp.stream((None,altered),True)

    def test_lookup_addresses_and_fixture_scope(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(camp.subprocess,"run") as runner:
            for changed,cart in enumerate((self.parent,self.trial)):
                camp.replay(Path(tmp),"default-"+str(changed),cart,changed)
                env = runner.call_args.kwargs["env"]
                self.assertNotIn("RS_SINON",env)
                self.assertEqual(env["RS_CAMP_SINON"],"ED63E9")
                self.assertEqual(env["RS_ACTOR"],"ED6269" if changed else "ED62DF")
                self.assertEqual(env["RS_BROOK"],"ED62CB ED62FA ED62FC" if changed else "ED6341 ED634D ED634F")
                self.assertIn('os.getenv("RS_BROOK")',Path(env["RS_BANK"]).read_text())

    def test_reject_changes(self):
        rom,base,report,*_ = self.parent
        for addr in (camp.CODE,camp.MASKS+511,camp.TITLE+127,camp.prev.HOOK,camp.FIRST,camp.STOP-1,camp.STOP,4004960,4003328,4004968):
            image = bytearray(base)
            image[addr] ^= 1
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                camp.script(rom,image,report)


if __name__=="__main__":
    unittest.main()
