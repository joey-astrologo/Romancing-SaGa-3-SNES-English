"""Regression checks for Mikhail’s response and live name."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import camp_grove as camp, latest, regression as r, brook_build


class CampGrove(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = brook_build.build()
        cls.snapshot = deepcopy(cls.parent[2:])
        cls.trial = camp.build(cls.parent)

    def test_image_and_storage(self):
        rom,image,report,events,rows,bits = self.trial
        self.assertEqual(self.snapshot,self.parent[2:])
        self.assertEqual(r.sha(image),"3a3d88b7b9fb93c06d04f7305fd86cb6dbfbcb823e8d52c8bad98fed82eb0b95")
        self.assertEqual(report["grove_parent"],r.sha(self.parent[1]))
        self.assertEqual((len(rows),report["passages"],len(bits)),(52,112,1469))
        self.assertEqual(report["used"],[8037,7766,8011])
        self.assertEqual(report["by_bank"],{"E1":494,"ED":628,"EF":347})
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        gaps = camp.nxt.free_ranges(image,rows)
        self.assertEqual([(f"{a:06X}",b-a) for a,b in gaps],report["script_gaps"])
        self.assertEqual([b-a for a,b in gaps],[155,413,13,181,11,1024,1536])
        self.assertEqual(sum(b-a for a,b in gaps),3333)
        for n,a,b in rows:
            if n==0x852:
                self.assertEqual((a,b),(0x2D619D,0x2D6A92))
                self.assertEqual(image[a:b],bytes.fromhex(events["852"]["copy"]))
                self.assertEqual(image[a:0x2D627A],self.parent[1][camp.START:camp.FIRST])
                self.assertEqual(image[camp.STOP:b],self.parent[1][camp.STOP:b])
            else:
                self.assertEqual(image[a:b],self.parent[1][a:b])

    def test_names_and_adjacent_edits(self):
        image = self.trial[1]
        self.assertEqual(image[camp.prev.HOOK:camp.prev.HOOK+4],bytes.fromhex("5c409bed"))

        self.assertEqual(image[0x2D62D6:0x2D62DD],bytes.fromhex("2c24 4a06 4e01e8"))
        self.assertEqual(image[0x2D6326:0x2D6328],bytes.fromhex("2c24"))
        event = self.trial[3]["852"]
        self.assertEqual(event["grove"]["actor"],0xED62DA)
        self.assertEqual(event["greeting"]["actor"],0xED61A2)
        self.assertEqual(event["vale"]["place"],0xED63EB)
        self.assertEqual(event["brook"]["resumes"],[0xED6204,0xED6233,0xED6235])
        for addr,routine in ((camp.hello.CODE,camp.hello.assemble(0xED61A2)),
                             (camp.brook.CODE,camp.brook.assemble(event["brook"]["resumes"])),
                             (camp.CODE,camp.assemble(0xED62DA))):
            self.assertEqual(image[addr:addr+len(routine)],routine)
        for key in ("grove","brook","vale","north","escort","greeting","podorui","request","place"):
            entry = event[key]
            self.assertTrue(bytes.fromhex(event["copy"])[entry["relative"]:].startswith(bytes.fromhex(entry["body"])))
        self.assertEqual(len({p for p in self.trial[5] if 0xED627A<p<0xED6365}),46)
        self.assertEqual(len({p for p in self.trial[5] if 0xED6365<p<0xED638C}),8)
        moved = camp.cursor_map(self.trial)["852"]
        for old,new in ((0xFC2541,0xED6202),(0xFC2543,0xED6204),(0xFC2551,0xED6235),
                        (0xFC255C,0xED6275),(0xFC2561,0xED627A),(0xFC2567,0xED62D6),
                        (0xFC2581,0xED6326),(0xFC2583,0xED6365),(0xFC258C,0xED638C)):
            self.assertEqual(moved[old],new)

    def test_timing_and_lookups(self):
        self.assertEqual([len(camp.stream(self.parent,False,i)) for i in range(3)],[6,24,9])
        self.assertEqual([len(camp.stream(self.trial,True,i)) for i in range(3)],[20,23,26])
        for key,length in (("default",3),("renamed",3),("custom",8)):
            seq = camp.stream(self.trial,True,1,key)
            self.assertEqual(len(seq),20+length)
            self.assertEqual(sum(pc.startswith("7E") for pc,end in seq),length+1)
            self.assertIn(("ED62DA" if key=="default" else "ED62DC","6A92"),seq)
        final = camp.stream(self.trial,True,2)
        for pc in ("ED6327","ED6364"):
            self.assertEqual(final.count((pc,"6A92")),3)
        self.assertEqual([camp.latin.compose(x,camp.batch.FONT)[1] for x in camp.TEXT],[169,113,59,168,187,127])
        altered = bytearray(self.trial[1])
        altered[0x2D62D9] ^= 1
        with self.assertRaisesRegex(ValueError,"Bad Monika lookup"):
            camp.stream((None,altered),True,1)

    def test_lookup_addresses_and_fixture_scope(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(camp.subprocess,"run") as runner:
            for changed,cart in enumerate((self.parent,self.trial)):
                camp.replay(Path(tmp),"default-"+str(changed),cart,changed)
                env = runner.call_args.kwargs["env"]
                self.assertNotIn("RS_SINON",env)
                self.assertEqual(env["RS_CAMP_SINON"],"ED63E9")
                self.assertEqual(env["RS_ACTOR"],"ED61A0" if changed else "ED6269")
                self.assertEqual(env["RS_BROOK"],"ED6202 ED6231 ED6233" if changed else "ED62CB ED62FA ED62FC")
                self.assertEqual(env["RS_GROVE"],"ED62D8" if changed else "FFFFFF")
                self.assertIn('os.getenv("RS_GROVE")',Path(env["RS_BANK"]).read_text())

    def test_reject_changes(self):
        rom,base,report,*_ = self.parent
        for addr in (camp.CODE,camp.CODE+63,camp.prev.HOOK,camp.FIRST,camp.STOP-1,0x21587B):
            image = bytearray(base)
            image[addr] ^= 1
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                camp.script(rom,image,report)


if __name__=="__main__":
    unittest.main()
