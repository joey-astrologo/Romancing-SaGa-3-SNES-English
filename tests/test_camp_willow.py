"""Regression checks for the Count Leonid exchange and edited names."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import camp_willow as camp, latest, regression as r, maple_build, compatibility


class CampWillow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = maple_build.build()
        cls.snapshot = deepcopy(cls.parent[2:])
        cls.trial = camp.build(cls.parent)

    def test_image_and_storage(self):
        rom,image,report,events,rows,bits = self.trial
        self.assertEqual(self.snapshot,self.parent[2:])
        self.assertEqual(r.sha(image),"cc069a82b21d85b8343926e77e7230512030ddf4525e3152fa72b14014ba343b")
        self.assertEqual(report["willow_parent"],r.sha(self.parent[1]))
        self.assertEqual((len(rows),report["passages"],len(bits)),(52,115,1566))
        self.assertEqual(report["used"],[8037,8112,8011])
        self.assertEqual(report["by_bank"],{"E1":494,"ED":725,"EF":347})
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        gaps = camp.nxt.free_ranges(image,rows)
        self.assertEqual([(f"{a:06X}",b-a) for a,b in gaps],report["script_gaps"])
        self.assertEqual([b-a for a,b in gaps],[155,67,13,181,11,1024,1536])
        self.assertEqual(sum(b-a for a,b in gaps),2987)
        for n,a,b in rows:
            if n==0x852:
                self.assertEqual((a,b),(0x2D6043,0x2D6A92))
                self.assertEqual(image[a:b],bytes.fromhex(events["852"]["copy"]))
                self.assertEqual(image[a:0x2D661A],self.parent[1][camp.START:camp.FIRST])
                self.assertEqual(image[camp.STOP:b],self.parent[1][camp.STOP:b])
            else:
                self.assertEqual(image[a:b],self.parent[1][a:b])

    def test_names_and_adjacent_edits(self):
        image = self.trial[1]
        self.assertEqual(image[camp.prev.HOOK:camp.prev.HOOK+4],bytes.fromhex("5c00c7ed"))

        self.assertEqual(image[0x2D66BD:0x2D66BF],bytes.fromhex("4afc"))
        self.assertEqual(image[0x2D66DE:0x2D66E0],bytes.fromhex("2c2a"))
        event = self.trial[3]["852"]
        self.assertEqual(event["maple"]["actor"],0xED66BF)
        self.assertEqual(event["greeting"]["actor"],0xED6048)
        self.assertEqual(event["brook"]["resumes"],[0xED60AA,0xED60D9,0xED60DB])
        self.assertEqual(event["grove"]["actor"],0xED6180)
        self.assertEqual(event["vale"]["place"],0xED6291)
        self.assertEqual(event["cedar"]["place"],0xED63C5)
        self.assertEqual(event["north"]["actor"],0xED645D)
        self.assertEqual(event["escort"]["actor"],0xED6585)
        self.assertEqual(event["podorui"]["resume"],0xED65C1)
        for addr,routine in [*camp.maple.name_code(event),(camp.CODE,camp.assemble(event["willow"]))]:
            self.assertEqual(image[addr:addr+len(routine)],routine)
        masks = camp.name_window.default_masks(camp.TEXT[1],camp.batch.FONT,12)
        self.assertEqual(image[camp.MASKS:camp.MASKS+384]+image[camp.LAST:camp.LAST+64],masks[:448])
        self.assertEqual(image[0x2D6647:0x2D664B],bytes.fromhex("4afe4a08"))
        self.assertEqual(image[0x2D667F:0x2D6686],bytes.fromhex("2c244a064e01e8"))
        for key in ("willow","maple","cedar","grove","brook","vale","north","escort","greeting","podorui","request","place"):
            entry = event[key]
            self.assertTrue(bytes.fromhex(event["copy"])[entry["relative"]:].startswith(bytes.fromhex(entry["body"])))
        self.assertEqual(len({p for p in self.trial[5] if 0xED661A<p<0xED6698}),25)
        moved = camp.cursor_map(self.trial)["852"]
        for old,new in ((0xFC26A1,0xED661A),(0xFC26A6,0xED6649),(0xFC26A8,0xED6647),
                        (0xFC26AA,0xED664B),(0xFC26BE,0xED667F),(0xFC26C0,0xED6681),
                        (0xFC26C2,0xED6683),(0xFC26C7,0xED6698),(0xFC26CA,0xED669B),
                        (0xFC26CC,0xED66BF),(0xFC26DD,0xED66DE),(0xFC26DE,0xED66DF)):
            self.assertEqual(moved[old],new)

    def test_timing_and_lookups(self):
        for changed,cart in enumerate((self.parent,self.trial)):
            seq = camp.stream(cart,changed,0)
            self.assertEqual(len(seq),34)
            pos = 11 if changed else 13
            self.assertEqual(seq[pos:pos+3],[(f"7E{i:04X}","D571") for i in (0xD56D,0xD56F,0xD571)])
            for key in camp.guard.CASES:
                seq = camp.stream(cart,changed,1,key)
                self.assertEqual(len(seq),16 if key=="custom" else 11)
                if changed:
                    self.assertEqual(seq[-5][0],"ED6683" if key=="default" else "ED6685")
        self.assertEqual([camp.latin.compose(x,camp.batch.FONT)[1] for x in camp.TEXT],[144,179,98,64])
        for addr,part in ((0x2D6648,0),(0x2D664A,0),(0x2D6682,1),(0x2D6685,1),(0x2D6698,1)):
            altered = bytearray(self.trial[1])
            altered[addr] ^= 1
            with self.assertRaises(ValueError):
                camp.stream((None,altered,*self.trial[2:]),True,part)

    def test_lookup_addresses_and_fixture_scope(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(camp.subprocess,"run") as runner:
            for changed,cart in enumerate((self.parent,self.trial)):
                camp.replay(Path(tmp),"default-"+str(changed),cart,changed)
                env = runner.call_args.kwargs["env"]
                self.assertNotIn("RS_SINON",env)
                self.assertEqual(env["RS_CAMP_SINON"],"ED628F" if changed else "ED62E7")
                self.assertEqual(env["RS_ACTOR"],"ED6046" if changed else "ED609E")
                self.assertEqual(env["RS_BROOK"],"ED60A8 ED60D7 ED60D9" if changed else "ED6100 ED612F ED6131")
                self.assertEqual(env["RS_MAPLE"],"ED66BD")
                self.assertEqual(env["RS_WILLOW"],"ED6647 ED6649 ED6681" if changed else "ED6679 ED6677 ED6691")
                self.assertIn('os.getenv("RS_WILLOW")',Path(env["RS_BANK"]).read_text())

    def test_reject_changes(self):
        rom,base,report,*_ = self.parent
        for addr in (camp.CODE,camp.CODE+223,camp.MASKS+383,camp.LAST+63,camp.prev.HOOK,
                     camp.FIRST,camp.STOP,4002992,4003008,4004976):
            image = bytearray(base)
            image[addr] ^= 1
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                camp.script(rom,image,report)

    def test_earlier_scenes_move_without_moving_ram(self):
        for file,check,delta,count in (("grove-reply.tsv",compatibility.grove_exchange,-346,77),
                                       ("cedar-reward.tsv",compatibility.cedar_reward,-136,58)):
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
        rows = ("9943 852 step ED6542 55 00 40 01 040E 030D 0E\n"
                "9943 852 glyph ED6543 8A 00 40 01 040E 030D 0E\n"
                "9945 852 return ED6546 50 00 40 01 040E 0300 00\n")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"windows.tsv"
            path.write_text(rows)
            args = (path.parent,self.trial[1],self.trial[5])
            with self.assertRaises(ValueError):
                camp.mc.observe(*args,escort_scroll=True)
            self.assertEqual(camp.mc.observe(*args,escort_scroll=True,escort_cursor=0xED6543)[1],{0xED6543})
            path.write_text(rows.replace("9945","9944"))
            with self.assertRaises(ValueError):
                camp.mc.observe(*args,escort_scroll=True,escort_cursor=0xED6543)


if __name__=="__main__":
    unittest.main()
