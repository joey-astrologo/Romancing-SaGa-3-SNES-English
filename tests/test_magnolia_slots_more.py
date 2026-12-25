"""New paired spell positions on protected Magnolia."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
import shutil

from tools import magnolia_slots_more as n


class ProtectedSlots(TestCase):
    def test_unapproved_base(self):
        with self.assertRaisesRegex(ValueError,"protected Magnolia"):
            n.edits(b"")

    @skipUnless(n.CART.is_file(),"requires protected Magnolia")
    def test_protected_reader(self):
        base=n.CART.read_bytes()
        trial=n.apply(base)
        self.assertEqual(n.r.sha(trial),n.SHA)
        self.assertEqual(base[0x5bda80:0x5bda9e],trial[0x5bda80:0x5bda9e])
        self.assertEqual([i for i in range(0x5bdf98,0x5bdfd2)if trial[i]!=base[i]],[0x5bdfb5])
        self.assertEqual(trial[0x5bdfb5],0x1c)
        undo=[(at,base[at:at+len(payload)])for at,payload in n.edits(base)]
        self.assertEqual(n.m.yew.join(trial,trial,undo),base)
        with self.assertRaisesRegex(ValueError,"protected Magnolia"):
            n.apply(trial)

    @skipUnless((n.PROOF/"results.json").exists(),"requires matched Magnolia replays")
    def test_five_positions(self):
        data=n.verify(n.PROOF)
        cases=data["slots"]
        self.assertEqual(sum(row["frames"] for row in cases.values()),11750)
        self.assertEqual(sum(row["video"]["samples"]for row in cases.values()),235)
        self.assertEqual(cases["sarah38"]["victory"],12335)
        self.assertEqual(cases["life"]["victory"],12395)
        self.assertEqual(cases["none"]["mp"],[5,4])
        self.assertEqual(data["item"],{"data_files":129,"frames":5})
        self.assertEqual(set(data["earlier"]),{"assisted/b0","assisted/cc","assisted/c6","ordinary","c0"})

    @skipUnless((n.PROOF/"results.json").exists(),"requires matched Magnolia replays")
    def test_balm_long_lookup(self):
        row=(n.PROOF/"trial/balm/draw.tsv").read_text()
        self.assertIn("9111 C2384F FD9A0D 1211 0002 00 0A 153D 0003 0010",row)
        self.assertNotIn("9111 C2384F FD9A0D 1211 0002 00 0A 153D 9A03 0010",row)

    @skipUnless((n.PROOF/"results.json").exists(),"requires matched Magnolia replays")
    def test_damaged_panel(self):
        original=n.PROOF/"control/life"
        with TemporaryDirectory()as tmp:
            shifted=Path(tmp)/"life"
            shutil.copytree(n.PROOF/"trial/life",shifted)
            file=shifted/"C23817.bin"
            raw=bytearray(file.read_bytes())
            raw[0x8e8]^=1
            file.write_bytes(raw)
            with self.assertRaisesRegex(ValueError,"border"):
                n._staging(original,shifted,"life","C23817")
