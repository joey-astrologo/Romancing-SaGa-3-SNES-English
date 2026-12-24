"""Regression checks for the introduction and live Sinon name."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import camp_vale as camp, latest, regression as r, ridge_build


class CampVale(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = ridge_build.build()
        cls.snapshot = deepcopy(cls.parent[2:])
        cls.trial = camp.build(cls.parent)

    def test_image_and_storage(self):
        rom,image,report,events,rows,bits = self.trial
        self.assertEqual(self.snapshot,self.parent[2:])
        self.assertEqual(r.sha(image),"b00107f1cade388f071d7687d0b606462eef7a86f511200267ad9ab2bc7996ff")
        self.assertEqual(report["vale_parent"],r.sha(self.parent[1]))
        self.assertEqual((len(rows),report["passages"],len(bits)),(52,110,1392))
        self.assertEqual(report["used"],[8037,7447,8011])
        self.assertEqual(report["by_bank"],{"E1":494,"ED":551,"EF":347})
        self.assertEqual(latest.apply(rom,latest.ips(image,report["spans"])),image)
        gaps = camp.nxt.free_ranges(image,rows)
        self.assertEqual([(f"{a:06X}",b-a) for a,b in gaps],report["script_gaps"])
        self.assertEqual([b-a for a,b in gaps],[155,732,13,181,11,1024,1536])
        self.assertEqual(sum(b-a for a,b in gaps),3652)
        for n,a,b in rows:
            if n==0x852:
                self.assertEqual((a,b),(0x2D62DC,0x2D6A92))
                self.assertEqual(image[a:b],bytes.fromhex(events["852"]["copy"]))
                self.assertEqual(image[a:0x2D638F],self.parent[1][camp.START:camp.FIRST])
                self.assertEqual(image[camp.STOP:b],self.parent[1][camp.STOP:b])
            else:
                self.assertEqual(image[a:b],self.parent[1][a:b])

    def test_names_and_adjacent_edits(self):
        image = self.trial[1]
        self.assertEqual(image[camp.prev.HOOK:camp.prev.HOOK+4],bytes.fromhex("5c009aed"))

        self.assertEqual(image[0x2D63E9:0x2D63F8],bytes.fromhex("3b0a")+camp.prev.SKIP*4+b"\x2c")
        self.assertEqual(image[camp.MASKS:camp.MASKS+192],
                         camp.name_window.default_masks(camp.TEXT[-1],camp.batch.FONT,8)[-192:])
        event = self.trial[3]["852"]
        self.assertEqual(event["vale"]["place"],0xED63EB)
        self.assertEqual(event["greeting"]["actor"],0xED62E1)
        self.assertEqual(event["north"]["actor"],0xED64E5)
        routine = camp.hello.assemble(0xED62E1)
        self.assertEqual(image[camp.hello.CODE:camp.hello.CODE+len(routine)],routine)
        for key in ("vale","north","escort","greeting","podorui","request","place"):
            entry = event[key]
            self.assertTrue(bytes.fromhex(event["copy"])[entry["relative"]:].startswith(bytes.fromhex(entry["body"])))
        self.assertEqual(len({p for p in self.trial[5] if 0xED638F<p<0xED63E9}),19)
        original = camp.north.cursor_map(self.parent)["852"]
        moved = camp.cursor_map(self.trial)["852"]
        self.assertEqual({original[p]:q for p,q in moved.items() if 0xED638F<=q<0xED63F7},
                         {0xED63D9:0xED638F,0xED63DB:0xED63E9})
        self.assertEqual(moved[0xFC25AD],0xED63F7)

    def test_timing_and_place(self):
        for changed,cart in enumerate((self.parent,self.trial)):
            sequence = camp.stream(cart,changed)
            self.assertEqual(len(sequence),30)
            i = 22 if changed else 3
            self.assertEqual(sequence[i:i+4],[(f"7E{p:04X}","D570") for p in range(0xD56D,0xD571)])
            self.assertEqual(sequence[i+4],("ED63EB" if changed else "ED63DD","6A92"))
        self.assertEqual([camp.latin.compose(x,camp.batch.FONT)[1] for x in camp.TEXT],[95,115,116])

    def test_lookup_addresses_and_fixture_scope(self):
        # RS_SINON is reserved for loading the opening's Sinon script.
        with tempfile.TemporaryDirectory() as tmp, patch.object(camp.subprocess,"run") as runner:
            for changed,cart in enumerate((self.parent,self.trial)):
                camp.replay(Path(tmp),"default-"+str(changed),cart,changed)
                env = runner.call_args.kwargs["env"]
                self.assertNotIn("RS_SINON",env)
                self.assertEqual(env["RS_CAMP_SINON"],"ED63E9" if changed else "ED63DB")
                self.assertEqual(env["RS_ACTOR"],"ED62DF" if changed else "ED6329")
                self.assertEqual(env["RS_PLACE"],"ED6491")
                self.assertEqual(env["RS_GODWIN"],"ED649B")
                self.assertEqual(env["RS_NORTH"],"ED64E3")
                self.assertIn('os.getenv("RS_CAMP_SINON")',Path(env["RS_BANK"]).read_text())

    def test_reject_changes(self):
        rom,base,report,*_ = self.parent
        for addr in (camp.CODE,camp.MASKS+191,camp.prev.HOOK,camp.FIRST,camp.STOP-1,camp.STOP,4005412):
            image = bytearray(base)
            image[addr] ^= 1
            with self.subTest(addr=hex(addr)),self.assertRaises(ValueError):
                camp.script(rom,image,report)


if __name__=="__main__":
    unittest.main()
