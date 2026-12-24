"""Checks for the private, single-entry Grand Slam experiment."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools import help_cart as cart


class GrandSlam(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        a=cart.demo.OUT/"aligned.sfc"
        b=cart.r.WORK/"rowan4/test.sfc"
        if a.is_file() and b.is_file():
            cls.aligned,cls.rowan=a.read_bytes(),b.read_bytes()
        else:
            from tools import rowan_build
            parent=rowan_build.build()
            cls.rowan=parent[1]
            cls.aligned=cart.rx.relocate(parent,align_miss=True)[0]
        cls.trial=cart.build(cls.aligned,cls.rowan)

    def test_only_guarded_changes_and_mirrored_checksums(self):
        restored=bytearray(self.trial)
        checksum=sum(restored)&65535
        for off in (0xffdc,0x40ffdc):
            self.assertEqual(restored[off:off+4],(checksum^65535).to_bytes(2,"little")+checksum.to_bytes(2,"little"))
            restored[off:off+4]=self.aligned[off:off+4]
        for p,old,new in cart.HOOKS:
            part=slice(p,p+len(old)//2)
            self.assertEqual(restored[part],bytes.fromhex(new))
            restored[part]=bytes.fromhex(old)
        for start,end in ((0x456000,0x456000+622),(0x456400,0x456f00)):
            restored[start:end]=self.aligned[start:end]
        self.assertEqual(restored,self.aligned)
        self.assertEqual(cart.r.sha(self.trial),cart.TRIAL)

    def test_reject_wrong_cartridge(self):
        for a,b in ((self.trial,self.rowan),(self.aligned,self.trial)):
            with self.assertRaisesRegex(ValueError,"aligned Rowan"):
                cart.build(a,b)

    def test_two_native_pages(self):
        k,row,blob,lines=cart.entries(self.rowan)[0]
        self.assertEqual((k,row["source"],row["budgets"]),(82,"skill_help:83",[11,11]))
        self.assertEqual(" ".join(lines),row["steam"])
        self.assertEqual(self.trial[0x456400:0x456f00:2],blob[704:])
        self.assertEqual(self.trial[0x456401:0x456f00:2],bytes(1408))

    def test_independent_native_runs(self):
        if not (cart.OUT/"trial/skills/0/transfer.tsv").is_file():
            self.skipTest("Use tools.help_cart --capture to record the native trial")
        report=cart.verify(cart.OUT,self.aligned,self.rowan)
        self.assertEqual(report["skills"]["active"],1049)
        race=report["race/skills"]
        self.assertEqual(race["active"],1051)
        self.assertEqual(race["transfers"][4],"14312 cancel")
        self.assertEqual(sum(" upload " in row for row in race["transfers"]),6)
        # A spurious second page in the transition tick must not be hidden by
        # the more permissive comparison for stale, unmapped tiles.
        _,_,blob,_=cart.entries(self.rowan)[0]
        with TemporaryDirectory() as tmp:
            path=Path(tmp)
            seq=bytearray((cart.OUT/"trial/race/skills/0/graphics.bin").read_bytes())
            start=(14313-cart.demo.BEGIN)*cart.demo.SIZE+648
            seq[start:start+1408:2]=blob[1408:]
            (path/"graphics.bin").write_bytes(seq)
            with self.assertRaisesRegex(ValueError,"Unexpected menu residue"):
                cart.check_planes(cart.OUT/"control/race/skills/0",path,blob,True)
