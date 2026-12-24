"""Audit the integrated Relay cartridge including the event and graphics pools."""
from contextlib import closing
import sqlite3
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from unittest.mock import patch

from tools import atlas_build, compatibility, latest, multibank as mb, regression as r
from tools import relay_build, relay_preview, storage


class RelayTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = atlas_build.build()
        cls.trial = relay_build.build(cls.parent)

    def test_cartridge(self):
        rom,image,report,*_ = self.trial
        self.assertEqual(r.sha(image),"9db767a31d1fd9cfb865872a432fd7a5b6aaea4507a33341729260edc0aed2d8")
        self.assertEqual((report["passages"],len(self.trial[4]),len(self.trial[5])),(105,52,1264))
        self.assertEqual(len(image),4*1024*1024)
        self.assertEqual(image[0x5D209:0x5D66B],rom[0x5D209:0x5D66B])
        self.assertEqual(image[0x53C06:0x53C09],self.parent[1][0x53C06:0x53C09])
        self.assertEqual(sum(image)&65535,int.from_bytes(image[0xFFDE:0xFFE0],"little"))

    def test_new_allocations(self):
        rom,image,report,*_ = self.parent
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            available = storage.runs(rom,storage.reserved(db,rom,report),minimum=5)
        for module in relay_build.MODULES:
            control = relay_build.control(self.parent,self.trial,module)
            for pos,data in module.edits(image):
                self.assertEqual(self.trial[1][pos:pos+len(data)],data)
                self.assertEqual(control[pos:pos+len(data)],image[pos:pos+len(data)])
                if len(data)>4:
                    self.assertTrue(any(a<=pos and pos+len(data)<=b for a,b in available),hex(pos))

    def test_capacity(self):
        self.assertEqual(relay_build.capacity(self.trial),
                         dict(bytes=4165,largest=1536,spans=7,directory_slots=21,before_camp=1245))
        for pos in (mb.CODE-1,mb.TABLE,mb.BITMAP,0x2D6000):
            bad = list(self.trial)
            bad[1] = bytearray(bad[1])
            bad[1][pos] ^= 1
            with self.subTest(offset=pos),self.assertRaises(ValueError):
                relay_build.capacity(bad)

    def test_reject_truncated_confirmation_trace(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"storage.tsv").write_text("727 exec C5F96C 000000 0000 0 0\n")
            with self.assertRaisesRegex(ValueError,"creation prompt"):
                compatibility.storage(root,self.trial,[])

    def test_reject_missing_or_wrong_greeting(self):
        with self.assertRaisesRegex(ValueError,"greeting draws"):
            compatibility.check_greeting([],[],set(),self.trial[5])
        subset = {p for p in self.trial[5] if 0xED64E6<p<0xED6540}
        with self.assertRaisesRegex(ValueError,"greeting frames"):
            compatibility.check_greeting([],[],subset,self.trial[5])

    def test_export(self):
        with TemporaryDirectory() as tmp,patch.object(latest,"DEST",Path(tmp)):
            save = Path(tmp)/"RS3-English-Relay.srm"
            save.write_bytes(b"private")
            relay_preview.publish(self.trial)
            ips = (Path(tmp)/relay_preview.IPS).read_bytes()
            self.assertEqual(r.sha(ips),"3e02e31f4c7488e114a1ad96002c7b08ab2fbea1d2351f9afe878009a481aaea")
            self.assertEqual(latest.apply(self.trial[0],ips),(Path(tmp)/relay_preview.ROM).read_bytes())
            self.assertEqual(save.read_bytes(),b"private")
