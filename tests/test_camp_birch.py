"""Regression checks for Mikhail's warning and the contiguous camp marker pools."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import camp_birch as camp, latest, regression as r, willow_build, compatibility


class CampBirch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = willow_build.build()
        cls.snapshot = deepcopy(cls.parent[2:])
        cls.trial = camp.build(cls.parent)

    def test_image_and_storage(self):
        rom,image,report,events,rows,bits = self.trial
        self.assertEqual(self.snapshot,self.parent[2:])
        self.assertEqual(r.sha(image),"0f9b3e69f1cdbcaa6060772962cc4531577218175847f018f6f104bf5dd6c18c")
        self.assertEqual(report["birch_parent"],r.sha(self.parent[1]))
        self.assertEqual((len(rows),report["passages"],len(bits)),(52,116,1600))
        self.assertEqual(report["used"],[8037,8179,8011])
        self.assertEqual(report["by_bank"],{"E1":494,"ED":759,"EF":347})
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        gaps = camp.nxt.free_ranges(image,rows)
        self.assertEqual([(f"{a:06X}",b-a) for a,b in gaps],report["script_gaps"])
        self.assertEqual([b-a for a,b in gaps],[155,13,181,11,959,1536])
        self.assertEqual(sum(b-a for a,b in gaps),2855)
        for n,a,b in rows:
            if n==0x852:
                self.assertEqual((a,b),(0x2D5FBF,0x2D6A92))
                self.assertEqual(image[a:b],bytes.fromhex(events["852"]["copy"]))
                self.assertEqual(image[a:0x2D6661],self.parent[1][camp.START:camp.FIRST])
                self.assertEqual(image[camp.STOP:b],self.parent[1][camp.STOP:b])
            else:
                self.assertEqual(image[a:b],self.parent[1][a:b])

    def test_names_and_adjacent_edits(self):
        image = self.trial[1]
        self.assertEqual(image[camp.prev.HOOK:camp.prev.HOOK+4],bytes.fromhex("5cc097ed"))

        self.assertEqual(image[0x2D6639:0x2D663B],bytes.fromhex("4afc"))
        self.assertEqual(image[0x2D665A:0x2D665C],bytes.fromhex("2c2a"))
        event = self.trial[3]["852"]
        self.assertEqual(event["maple"]["actor"],0xED663B)
        self.assertEqual(event["greeting"]["actor"],0xED5FC4)
        self.assertEqual(event["brook"]["resumes"],[0xED6026,0xED6055,0xED6057])
        self.assertEqual(event["grove"]["actor"],0xED60FC)
        self.assertEqual(event["vale"]["place"],0xED620D)
        self.assertEqual(event["cedar"]["place"],0xED6341)
        self.assertEqual(event["north"]["actor"],0xED63D9)
        self.assertEqual(event["escort"]["actor"],0xED6501)
        self.assertEqual(event["podorui"]["resume"],0xED653D)
        for addr,routine in [*camp.name_code(event),(camp.CODE,camp.assemble(event["birch"]["actor"]))]:
            self.assertEqual(image[addr:addr+len(routine)],routine)
        self.assertEqual(image[0x2D6661:0x2D6666],bytes.fromhex("4a064e01e8"))
        self.assertEqual(event["birch"]["actor"],0xED6663)
        self.assertEqual(event["birch"]["pause"],0xED66E1)
        for key in ("birch","willow","maple","cedar","grove","brook","vale","north","escort","greeting","podorui","request","place"):
            entry = event[key]
            self.assertTrue(bytes.fromhex(event["copy"])[entry["relative"]:].startswith(bytes.fromhex(entry["body"])))
        self.assertEqual(len({p for p in self.trial[5] if 0xED6661<p<0xED671F}),34)
        moved = camp.cursor_map(self.trial)["852"]
        for old,new in ((0xFC251E,0xED5FBF),(0xFC2523,0xED5FC4),(0xFC26C2,0xED65FF),
                        (0xFC26CC,0xED663B),(0xFC26DD,0xED665A),(0xFC26E4,0xED6661),
                        (0xFC26E9,0xED6661),(0xFC26EB,0xED6663),(0xFC270B,0xED66E1),
                        (0xFC270C,0xED66E2),(0xFC271E,0xED671F),(0xFC271F,0xED6720)):
            self.assertEqual(moved[old],new)

    def test_timing_and_lookups(self):
        for changed,cart in enumerate((self.parent,self.trial)):
            for key in camp.guard.CASES:
                seq = camp.stream(cart,changed,0,key)
                self.assertEqual(len(seq),40 if key=="custom" else 35)
                self.assertEqual(len(camp.stream(cart,changed,1,key)),15)
                start = 1 if changed else 6
                self.assertEqual(seq[start][0],"7ED56D")
                if changed:
                    self.assertEqual(seq[10 if key=="custom" else 5][0],"ED6663" if key=="default" else "ED6665")
        self.assertEqual([camp.latin.compose(x,camp.batch.FONT)[1] for x in camp.TEXT],[57,171,121,167])
        for addr,part in ((0x2D6662,0),(0x2D6665,0),(0x2D66E1,0),(0x2D671F,1)):
            altered = bytearray(self.trial[1])
            altered[addr] ^= 1
            with self.assertRaises(ValueError):
                camp.stream((None,altered,*self.trial[2:]),True,part)

    def test_overflow(self):
        _,image,audit,_,rows,bits = self.trial
        self.assertEqual(audit["overflow_used"],[1525,65,0])
        main,extra = camp.nxt.bitmaps(bits)
        self.assertEqual(image[camp.nxt.BITMAP:camp.nxt.BITMAP+512],extra)
        self.assertEqual(image[camp.mb.BITMAP:camp.mb.BITMAP+len(main)],main)
        self.assertEqual(sum(bin(x).count("1") for x in extra),75)
        self.assertEqual(len([p for p in bits if 0xED5FBF<p<=0xED6000]),11)
        for bad in ((0x852,0x2D5BFF,0x2D6A92),(0x851,0x2D5FBF,0x2D6A92),
                    (0x852,0x2D5FBF,0x2D8001),(0x851,0x2D5FFF,0x2D6000)):
            changed = [row for row in rows if row[0]!=0x852]+[bad]
            with self.assertRaises(ValueError):
                camp.nxt.free_ranges(image,changed)

    def test_overflow_access_scope(self):
        build = None,b"",dict(dispatch=116,birch=61003),{},[(0x852,0x2D5FBF,0x2D6A92)],set()
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = folder/"storage.tsv"
            valid = ("6041 exec EDFE74 ED5FC9 6A92 0 1\n6041 read E15B39 ED5FC9 6A92 0 1\n"
                     "6041 read EDFE6C ED5FC9 6A92 0 1\n")
            path.write_text(valid)
            counts = compatibility.storage(folder,build,[])
            self.assertEqual((counts["overflow_calls"],counts["overflow_reads"]),(1,1))
            for find,replace in (("EDFE74","EDFE75"),("E15B39","E15B38"),("EDFE6C","EDFE6D"),
                                 ("ED5FC9","ED5FBF"),("6A92","6A91"),("0 1","0 0")):
                path.write_text(valid.replace(find,replace))
                with self.assertRaises(ValueError):
                    compatibility.storage(folder,build,[])

    def test_lookup_addresses_and_fixture_scope(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(camp.subprocess,"run") as runner:
            for changed,cart in enumerate((self.parent,self.trial)):
                camp.replay(Path(tmp),"default-"+str(changed),cart,changed)
                env = runner.call_args.kwargs["env"]
                self.assertNotIn("RS_SINON",env)
                self.assertEqual(env["RS_CAMP_SINON"],"ED620B" if changed else "ED628F")
                self.assertEqual(env["RS_ACTOR"],"ED5FC2" if changed else "ED6046")
                self.assertEqual(env["RS_BROOK"],"ED6024 ED6053 ED6055" if changed else "ED60A8 ED60D7 ED60D9")
                self.assertEqual(env["RS_MAPLE"],"ED6639" if changed else "ED66BD")
                self.assertEqual(env["RS_WILLOW"],"ED65C3 ED65C5 ED65FD" if changed else "ED6647 ED6649 ED6681")
                self.assertEqual(env["RS_BIRCH"],"ED6661" if changed else "ED66EA")
                self.assertIn('os.getenv("RS_BIRCH")',Path(env["RS_BANK"]).read_text())

    def test_gallery_captions_and_pages(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(r,"WORK",Path(tmp)):
            root = Path(tmp)
            for k in camp.guard.ROUTES:
                for path in (root/(k+"-base"),root/k):
                    path.mkdir()
                    (path/"prepare.png").write_bytes(b"prepare")
            for k in camp.guard.CASES:
                for path in (root/(k+"-base"),root/(k+"-trial")):
                    path.mkdir()
                    if k=="default":
                        (path/"page17.png").write_bytes(b"warning")
                    (path/"page18.png").write_bytes(b"departure")
            camp.gallery(root)
            body = (root/"camp-birch-review.html").read_text()
            self.assertEqual(body.count("<figcaption>Willow</figcaption>"),8)
            self.assertEqual(body.count("<figcaption>Birch</figcaption>"),8)
            self.assertEqual(body.count("data:image/png;base64,"),16)

    def test_reject_changes(self):
        rom,base,report,*_ = self.parent
        for addr in (camp.CODE,camp.CODE+63,camp.prev.HOOK,camp.FIRST,camp.STOP,4002992):
            image = bytearray(base)
            image[addr] ^= 1
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                camp.script(rom,image,report)

    def test_earlier_scenes_move_without_moving_ram(self):
        for file,check,delta,count in (("grove-reply.tsv",compatibility.grove_exchange,-478,77),
                                       ("cedar-reward.tsv",compatibility.cedar_reward,-268,58)):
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
        rows = ("9943 852 step ED64BE 55 00 40 01 040E 030D 0E\n"
                "9943 852 glyph ED64BF 8A 00 40 01 040E 030D 0E\n"
                "9945 852 return ED64C2 50 00 40 01 040E 0300 00\n")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"windows.tsv"
            path.write_text(rows)
            args = (path.parent,self.trial[1],self.trial[5])
            with self.assertRaises(ValueError):
                camp.mc.observe(*args,escort_scroll=True)
            self.assertEqual(camp.mc.observe(*args,escort_scroll=True,escort_cursor=0xED64BF)[1],{0xED64BF})
            path.write_text(rows.replace("9945","9944"))
            with self.assertRaises(ValueError):
                camp.mc.observe(*args,escort_scroll=True,escort_cursor=0xED64BF)


if __name__=="__main__":
    unittest.main()
