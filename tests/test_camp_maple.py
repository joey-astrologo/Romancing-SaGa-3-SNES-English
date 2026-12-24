"""Regression checks for Monika’s acceptance and the Brother lookup."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import camp_maple as camp, latest, regression as r, cedar_build, compatibility


class CampMaple(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = cedar_build.build()
        cls.snapshot = deepcopy(cls.parent[2:])
        cls.trial = camp.build(cls.parent)

    def test_image_and_storage(self):
        rom,image,report,events,rows,bits = self.trial
        self.assertEqual(self.snapshot,self.parent[2:])
        self.assertEqual(r.sha(image),"519ab611247b409f856424c5fb895bec53eaa60657d2321a2192fcf98604232c")
        self.assertEqual(report["maple_parent"],r.sha(self.parent[1]))
        self.assertEqual((len(rows),report["passages"],len(bits)),(52,114,1541))
        self.assertEqual(report["used"],[8037,8024,8011])
        self.assertEqual(report["by_bank"],{"E1":494,"ED":700,"EF":347})
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        gaps = camp.nxt.free_ranges(image,rows)
        self.assertEqual([(f"{a:06X}",b-a) for a,b in gaps],report["script_gaps"])
        self.assertEqual([b-a for a,b in gaps],[155,155,13,181,11,1024,1536])
        self.assertEqual(sum(b-a for a,b in gaps),3075)
        for n,a,b in rows:
            if n==0x852:
                self.assertEqual((a,b),(0x2D609B,0x2D6A92))
                self.assertEqual(image[a:b],bytes.fromhex(events["852"]["copy"]))
                self.assertEqual(image[a:0x2D669B],self.parent[1][camp.START:camp.FIRST])
                self.assertEqual(image[camp.STOP:b],self.parent[1][camp.STOP:b])
            else:
                self.assertEqual(image[a:b],self.parent[1][a:b])

    def test_names_and_adjacent_edits(self):
        image = self.trial[1]
        self.assertEqual(image[camp.prev.HOOK:camp.prev.HOOK+4],bytes.fromhex("5c809bed"))

        self.assertEqual(image[0x2D66BD:0x2D66BF],bytes.fromhex("4afc"))
        self.assertEqual(image[0x2D66DE:0x2D66E0],bytes.fromhex("2c2a"))
        event = self.trial[3]["852"]
        self.assertEqual(event["maple"]["actor"],0xED66BF)
        self.assertEqual(event["greeting"]["actor"],0xED60A0)
        self.assertEqual(event["brook"]["resumes"],[0xED6102,0xED6131,0xED6133])
        self.assertEqual(event["grove"]["actor"],0xED61D8)
        self.assertEqual(event["vale"]["place"],0xED62E9)
        self.assertEqual(event["cedar"]["place"],0xED641D)
        self.assertEqual(event["north"]["actor"],0xED64B5)
        self.assertEqual(event["escort"]["actor"],0xED65DD)
        self.assertEqual(event["podorui"]["resume"],0xED6619)
        for addr,routine in [*camp.name_code(event),(camp.CODE,camp.assemble(0xED66BF))]:
            self.assertEqual(image[addr:addr+len(routine)],routine)
        self.assertEqual(image[camp.brook.MASKS:camp.brook.MASKS+192],
                         camp.name_window.default_masks(camp.TEXT[1],camp.batch.FONT,6)[:192])
        for key in ("maple","cedar","grove","brook","vale","north","escort","greeting","podorui","request","place"):
            entry = event[key]
            self.assertTrue(bytes.fromhex(event["copy"])[entry["relative"]:].startswith(bytes.fromhex(entry["body"])))
        self.assertEqual(len({p for p in self.trial[5] if 0xED669B<p<0xED66DE}),14)
        moved = camp.cursor_map(self.trial)["852"]
        for old,new in ((0xFC2583,0xED6263),(0xFC2591,0xED62E7),(0xFC25AD,0xED62F5),
                        (0xFC2603,0xED641D),(0xFC2606,0xED6420),(0xFC26CA,0xED669B),
                        (0xFC26CC,0xED66BF),(0xFC26DD,0xED66DE),(0xFC26DE,0xED66DF)):
            self.assertEqual(moved[old],new)

    def test_timing_and_lookups(self):
        for changed,cart in enumerate((self.parent,self.trial)):
            seq = camp.stream(cart,changed)
            self.assertEqual(len(seq),21)
            pos = 9 if changed else 1
            self.assertEqual(seq[pos:pos+4],[(f"7E{i:04X}","D571") for i in (0xD56D,0xD56E,0xD570,0xD571)])
        self.assertEqual([camp.latin.compose(x,camp.batch.FONT)[1] for x in camp.TEXT],[99,82,50])
        altered = bytearray(self.trial[1])
        altered[0x2D66BE] ^= 1
        with self.assertRaisesRegex(ValueError,"Changed Brother lookup"):
            camp.stream((None,altered),True)

    def test_lookup_addresses_and_fixture_scope(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(camp.subprocess,"run") as runner:
            for changed,cart in enumerate((self.parent,self.trial)):
                camp.replay(Path(tmp),"default-"+str(changed),cart,changed)
                env = runner.call_args.kwargs["env"]
                self.assertNotIn("RS_SINON",env)
                self.assertEqual(env["RS_CAMP_SINON"],"ED62E7" if changed else "ED6317")
                self.assertEqual(env["RS_ACTOR"],"ED609E" if changed else "ED60CE")
                self.assertEqual(env["RS_BROOK"],"ED6100 ED612F ED6131" if changed else "ED6130 ED615F ED6161")
                self.assertEqual(env["RS_GROVE"],"ED61D6" if changed else "ED6206")
                self.assertEqual(env["RS_CEDAR"],"ED641B" if changed else "ED644B")
                self.assertEqual(env["RS_MAPLE"],"ED66BD" if changed else "ED66CB")
                self.assertIn('os.getenv("RS_MAPLE")',Path(env["RS_BANK"]).read_text())

    def test_reject_changes(self):
        rom,base,report,*_ = self.parent
        for addr in (camp.CODE,camp.CODE+127,camp.brook.MASKS+191,camp.prev.HOOK,camp.FIRST,camp.STOP,4004960):
            image = bytearray(base)
            image[addr] ^= 1
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                camp.script(rom,image,report)

    def test_earlier_scenes_move_without_moving_ram(self):
        for file,check,delta,count in (("grove-reply.tsv",compatibility.grove_exchange,-258,77),
                                       ("cedar-reward.tsv",compatibility.cedar_reward,-48,58)):
            steps = []
            for line in (r.TEST/file).read_text().splitlines():
                frame,pc,code,*rest = line.split()
                pos = int(pc,16)
                steps.append((int(frame),pos+(delta if pos>>16==0xED else 0),int(code,16),*rest))
            bits = self.trial[5]
            self.assertEqual(len(check(steps,bits,delta)),count)
            with self.assertRaises(ValueError):
                check(steps,bits)
            with self.assertRaises(ValueError):
                check([(f,pc+(delta if pc>>16==0x7E else 0),*row) for f,pc,*row in steps],bits,delta)

    def test_shifted_escort_scroll(self):
        rows = ("9943 852 step ED659A 55 00 40 01 040E 030D 0E\n"
                "9943 852 glyph ED659B 8A 00 40 01 040E 030D 0E\n"
                "9945 852 return ED659E 50 00 40 01 040E 0300 00\n")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"windows.tsv"
            path.write_text(rows)
            args = (path.parent,self.trial[1],self.trial[5])
            with self.assertRaises(ValueError):
                camp.mc.observe(*args,escort_scroll=True)
            self.assertEqual(camp.mc.observe(*args,escort_scroll=True,escort_cursor=0xED659B)[1],{0xED659B})
            path.write_text(rows.replace("9945","9944"))
            with self.assertRaises(ValueError):
                camp.mc.observe(*args,escort_scroll=True,escort_cursor=0xED659B)


if __name__=="__main__":
    unittest.main()
