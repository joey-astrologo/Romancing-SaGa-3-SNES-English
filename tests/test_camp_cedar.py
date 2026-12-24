"""Regression checks for Mikhail’s promise and the Loanne lookup."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import camp_cedar as camp, latest, regression as r, grove_build


class CampCedar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = grove_build.build()
        cls.snapshot = deepcopy(cls.parent[2:])
        cls.trial = camp.build(cls.parent)

    def test_image_and_storage(self):
        rom,image,report,events,rows,bits = self.trial
        self.assertEqual(self.snapshot,self.parent[2:])
        self.assertEqual(r.sha(image),"b4ed2ec8ca0d447376c0ab599698645281d8fe6b31f10a8e4486ac927708614f")
        self.assertEqual(report["cedar_parent"],r.sha(self.parent[1]))
        self.assertEqual((len(rows),report["passages"],len(bits)),(52,113,1527))
        self.assertEqual(report["used"],[8037,7976,8011])
        self.assertEqual(report["by_bank"],{"E1":494,"ED":686,"EF":347})
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        gaps = camp.nxt.free_ranges(image,rows)
        self.assertEqual([(f"{a:06X}",b-a) for a,b in gaps],report["script_gaps"])
        self.assertEqual([b-a for a,b in gaps],[155,203,13,181,11,1024,1536])
        self.assertEqual(sum(b-a for a,b in gaps),3123)
        for n,a,b in rows:
            if n==0x852:
                self.assertEqual((a,b),(0x2D60CB,0x2D6A92))
                self.assertEqual(image[a:b],bytes.fromhex(events["852"]["copy"]))
                self.assertEqual(image[a:0x2D632C],self.parent[1][camp.START:camp.FIRST])
                self.assertEqual(image[camp.STOP:b],self.parent[1][camp.STOP:b])
            else:
                self.assertEqual(image[a:b],self.parent[1][a:b])

    def test_names_and_adjacent_edits(self):
        image = self.trial[1]
        self.assertEqual(image[camp.prev.HOOK:camp.prev.HOOK+4],bytes.fromhex("5cd0c5ef"))

        self.assertEqual(image[0x2D6387:0x2D6389],bytes.fromhex("2c24"))
        self.assertEqual(image[0x2D644B:0x2D6450],bytes.fromhex("3b08 2c4f40"))
        event = self.trial[3]["852"]
        self.assertEqual(event["cedar"]["place"],0xED644D)
        self.assertEqual(event["greeting"]["actor"],0xED60D0)
        self.assertEqual(event["brook"]["resumes"],[0xED6132,0xED6161,0xED6163])
        self.assertEqual(event["grove"]["actor"],0xED6208)
        self.assertEqual(event["vale"]["place"],0xED6319)
        for addr,routine in ((camp.hello.CODE,camp.hello.assemble(0xED60D0)),
                             (camp.brook.CODE,camp.brook.assemble(event["brook"]["resumes"])),
                             (camp.grove.CODE,camp.grove.assemble(0xED6208)),
                             (camp.vale.CODE,camp.vale.assemble(0xED6319)),
                             (camp.CODE,camp.assemble(0xED644D))):
            self.assertEqual(image[addr:addr+len(routine)],routine)
        self.assertEqual(image[camp.MASKS:camp.MASKS+256],
                         camp.name_window.default_masks(camp.TEXT[-1],camp.batch.FONT,12)[-256:])
        for key in ("cedar","grove","brook","vale","north","escort","greeting","podorui","request","place"):
            entry = event[key]
            self.assertTrue(bytes.fromhex(event["copy"])[entry["relative"]:].startswith(bytes.fromhex(entry["body"])))
        self.assertEqual(len({p for p in self.trial[5] if 0xED632C<p<0xED6387}),19)
        self.assertEqual(len({p for p in self.trial[5] if 0xED6388<p<0xED644B}),39)
        moved = camp.cursor_map(self.trial)["852"]
        for old,new in ((0xFC2583,0xED6293),(0xFC2591,0xED6317),(0xFC25AD,0xED6325),
                        (0xFC25B4,0xED632C),(0xFC25CC,0xED6387),(0xFC25E9,0xED644B),
                        (0xFC25EB,0xED644D),(0xFC2603,0xED644D),(0xFC2606,0xED6450)):
            self.assertEqual(moved[old],new)

    def test_timing_and_lookups(self):
        for changed,cart in enumerate((self.parent,self.trial)):
            first,second = (camp.stream(cart,changed,i) for i in range(2))
            self.assertEqual((len(first),len(second)),(20,53))
            for pc in camp.SCROLLS[changed]:
                self.assertEqual(second.count((f"{pc:06X}","6A92")),3)
            pos = 48 if changed else 27
            self.assertEqual(second[pos:pos+5],[(f"7E{i:04X}","D571") for i in range(0xD56D,0xD572)])
        self.assertEqual([camp.latin.compose(x,camp.batch.FONT)[1] for x in camp.TEXT],[145,138,150,157,173,189])
        altered = bytearray(self.trial[1])
        altered[0x2D644C] ^= 1
        with self.assertRaisesRegex(ValueError,"Bad Loanne lookup"):
            camp.stream((None,altered),True,1)

    def test_lookup_addresses_and_fixture_scope(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(camp.subprocess,"run") as runner:
            for changed,cart in enumerate((self.parent,self.trial)):
                camp.replay(Path(tmp),"default-"+str(changed),cart,changed)
                env = runner.call_args.kwargs["env"]
                self.assertNotIn("RS_SINON",env)
                self.assertEqual(env["RS_CAMP_SINON"],"ED6317" if changed else "ED63E9")
                self.assertEqual(env["RS_ACTOR"],"ED60CE" if changed else "ED61A0")
                self.assertEqual(env["RS_BROOK"],"ED6130 ED615F ED6161" if changed else "ED6202 ED6231 ED6233")
                self.assertEqual(env["RS_GROVE"],"ED6206" if changed else "ED62D8")
                self.assertEqual(env["RS_CEDAR"],"ED644B" if changed else "ED6433")
                self.assertIn('os.getenv("RS_CEDAR")',Path(env["RS_BANK"]).read_text())

    def test_reject_changes(self):
        rom,base,report,*_ = self.parent
        for addr in (camp.CODE,camp.CODE+127,camp.MASKS+255,camp.prev.HOOK,camp.FIRST,camp.STOP,4005392):
            image = bytearray(base)
            image[addr] ^= 1
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                camp.script(rom,image,report)


if __name__=="__main__":
    unittest.main()
