"""Private Hazel cartridge, directory and paired expansion checks."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import alder_build, brook_storage, camp_hazel, digits_hazel, hazel_build
from tools import hazel_expansion as exp, hazel_preview as preview, latest, relay_build
from tools import regression as r, script_progress


class Hazel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=alder_build.build()
        cls.trial=hazel_build.build(cls.parent)
        cls.cart,cls.spans,cls.moved=exp.relocate(cls.trial)

    def test_save_and_field_use_proportional_names(self):
        from tools import player_check
        for version in preview.VERSIONS:
            self.assertIn(version,player_check.FIELD_VERSIONS)
            self.assertIn(version,player_check.PROPORTIONAL)

    def test_composition(self):
        _,image,report,_,rows,markers=self.trial
        self.assertEqual(r.sha(image),exp.PARENT)
        self.assertEqual((len(rows),len(markers),report["passages"]),(53,1704,124))
        self.assertEqual(sum(image)&65535,int.from_bytes(image[0xffde:0xffe0],"little"))
        previous=script_progress.translated(self.parent)
        lines=script_progress.translated(self.trial)
        self.assertEqual({k:v for k,v in lines.items() if k not in previous},
                         {n:0x853 for n in (61239,61252,61274)})
        self.assertTrue(previous.items()<=lines.items())
        base=digits_hazel.control(self.parent,self.trial)
        self.assertEqual(r.sha(base),report["hazel_lp_parent"])
        self.assertEqual(digits_hazel.apply(base),image)
        with self.assertRaisesRegex(ValueError,"Expected Alder"):
            hazel_build.build(self.trial)

    def test_gap_and_guard(self):
        capacity=relay_build.capacity(self.trial)
        self.assertEqual((capacity["bytes"],capacity["largest"],capacity["directory_slots"]),(1844,959,20))
        for pos in (0x2f7723,0x2f7fdf,0x2f892c,0x2f899d,camp_hazel.CODE,camp_hazel.LIMIT-1):
            changed=bytearray(self.trial[1])
            changed[pos]^=1
            with self.subTest(pos=pos),self.assertRaisesRegex(ValueError,"Hazel EF pool"):
                brook_storage.verify(Path("."),self.parent,(None,changed,*self.trial[2:]),brook_storage.ALDER)
        fake=(*self.trial[:5],self.trial[5]|{0xef8c41})
        with self.assertRaisesRegex(ValueError,"EF name reader"):
            relay_build.capacity(fake)

    def test_expanded_ef(self):
        self.assertEqual(r.sha(self.cart),exp.EXPANDED)
        self.assertEqual((len(self.spans),len(self.moved)),(46,1592))
        self.assertEqual(self.spans[0x853],(0xef7414,0xef7724))
        self.assertEqual(self.cart[0x437414:0x437724],self.trial[1][0x2f7414:0x2f7724])
        self.assertEqual(self.cart[0x2f8800:0x2f8e00],self.trial[1][0x2f8800:0x2f8e00])
        self.assertEqual(len({m for m in self.trial[5] if 0xef892c<m<=0xef899e}),9)
        self.assertFalse({0x5f4,0x854}&self.spans.keys())
        self.assertEqual(self.cart[0x2f6000:0x2f8000],b"\xff"*8192)
        with self.assertRaisesRegex(ValueError,"Expected Hazel"):
            exp.relocate(self.parent)

    def test_unchanged_wram_and_bank_specific_cursors(self):
        for kind in ("bold853","live","keyboard853","kana853","returned"):
            data=f"14321 {kind} 7ED56D D571 02 EF75CC 7724 95E5A08E".split()
            result=exp.exp.mapped(data.copy(),"trace",self.spans)
            self.assertEqual(result[:5],data[:5])
            self.assertEqual(result[5:],["4375CC","7724","95E5A08E"])
        row="7861 event 5F4 EF 892C 899E".split()
        self.assertEqual(exp.exp.mapped(row.copy(),"trace",self.spans),row)

    def test_private_export(self):
        with tempfile.TemporaryDirectory() as temp,patch.object(latest,"DEST",Path(temp)):
            rom=latest.DEST/preview.ROM
            save=rom.with_suffix(".srm")
            save.write_bytes(b"retain")
            preview.publish(self.trial)
            ips=(latest.DEST/preview.IPS).read_bytes()
            self.assertEqual(r.sha(ips),"1f559149ea3ed670502376ca968edf39261bd065f9ea26ebc6537fa728702d71")
            self.assertEqual(latest.apply(self.trial[0],ips),rom.read_bytes())
            self.assertEqual(rom.read_bytes(),self.trial[1])
            self.assertEqual(save.read_bytes(),b"retain")
