"""Cross-component safety, output integrity, and test-cartridge compression."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import directory_trial, event_storage, harbor_build, harbor_preview, latest, regression as r
from tools import relay_build, roster, storage, tech_list


class HarborTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = relay_build.build()
        cls.trial = harbor_build.build(cls.parent)

    def test_cartridge(self):
        rom,image,report,_,rows,markers = self.trial
        self.assertEqual(r.sha(image),"3790d338298169efe60f4b69c4b82a572440996f9a21f5048aef8703d1fa2c32")
        self.assertEqual(report["harbor_parent"],"b389b4c5c51868b4550f8c514d3c7c0085060f50f7116dc0ccee7e3aedfd6895")
        self.assertEqual((report["passages"],len(rows),len(markers)),(107,52,1276))
        self.assertEqual(len(image),4*1024*1024)
        self.assertEqual(image[0x3D1480:0x3D14C0],rom[0x3D1480:0x3D14C0])
        self.assertEqual(sum(image)&65535,int.from_bytes(image[0xFFDE:0xFFE0],"little"))
        self.assertEqual(relay_build.capacity(self.trial),
                         dict(bytes=4104,largest=1536,spans=7,directory_slots=21,before_camp=1184))

    def test_allocations_and_isolation(self):
        rom,image,report,*_ = self.parent
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            available = storage.runs(rom,storage.reserved(db,rom,report),minimum=5)
        for module in harbor_build.MODULES:
            control = harbor_build.control(self.parent,self.trial,module)
            self.assertEqual(module.apply(control),self.trial[1])
            for pos,data in module.edits(image):
                self.assertEqual(control[pos:pos+len(data)],image[pos:pos+len(data)])
                if pos in module.REPLACEMENTS:
                    self.assertEqual(r.sha(image[pos:pos+len(data)]),module.REPLACEMENTS[pos])
                elif len(data)>4:
                    self.assertTrue(any(a<=pos and pos+len(data)<=b for a,b in available),hex(pos))

    def test_guarded_reader(self):
        address,digest = next(iter(tech_list.REPLACEMENTS.items()))
        data = dict(tech_list.edits(self.parent[1]))[address]
        for chunks,guards in (([(address,data)],{}), ([(address,data)],{address:"0"*64}),
                              ([(address,data[:-1])],{address:digest}),([],{address:digest})):
            with self.subTest(length=len(chunks)),self.assertRaisesRegex(ValueError,"replacement"):
                roster.combine(self.parent,chunks,replacements=guards)

    def test_export(self):
        with TemporaryDirectory() as tmp,patch.object(latest,"DEST",Path(tmp)):
            save = Path(tmp)/"RS3-English-Harbor.srm"
            save.write_bytes(b"private")
            harbor_preview.publish(self.trial)
            ips = (Path(tmp)/harbor_preview.IPS).read_bytes()
            self.assertEqual(r.sha(ips),"8669a76d7646df5ebd395e3c8e426597912cff23765d54f884e3fde328cf2995")
            self.assertEqual(latest.apply(self.trial[0],ips),self.trial[1])
            self.assertEqual(save.read_bytes(),b"private")

    def test_expanded_directory(self):
        mb = directory_trial.mb
        new = directory_trial.expand(self.trial)
        image = self.trial[1]
        self.assertEqual(r.sha(new),"3ec8384e37a4a8731bf13131a078230f5ed4f8c6578f147f96322fcb169d99f8")
        self.assertEqual(len(new),8388608)
        self.assertEqual(new[0x410000:0x410000+364],image[mb.TABLE:mb.TABLE+364])
        self.assertEqual(new[mb.TABLE:mb.TABLE+364],b"\xff"*364)
        for pos in (0xffde,0x40ffde):
            self.assertEqual(int.from_bytes(new[pos:pos+2],"little"),sum(new)&65535)
        for pos in (mb.TABLE,directory_trial.selector.CODE):
            bad = list(self.trial)
            bad[1] = bytearray(image)
            bad[1][pos] ^= 1
            with self.subTest(offset=pos),self.assertRaises(ValueError):
                directory_trial.expand(bad)

    def test_native_fixture_separate(self):
        rows,fixture,size = event_storage.fixture(self.trial)
        self.assertNotEqual(fixture,self.trial[1])
        self.assertEqual((len(rows),sum(len(d) for _,d,_ in rows),sum(len(z) for _,_,z in rows),size),
                         (48,24568,23074,104))


class StreamTest(unittest.TestCase):
    def test_boundaries_and_overlap(self):
        for data in [b"\0",bytes(range(256)),b"A"*131,b"ABA"*200,b"\0\xff"*100]:
            self.assertEqual(event_storage.unpack(event_storage.pack(data),len(data)),data)
        self.assertEqual(event_storage.pack(b"A"*131),b"\x01A\xff\0\0\0")

    def test_bad_stream(self):
        for data in [b"",b"\0",b"\x01A",b"\x01A\0B",b"\x02A",b"\x80\0",b"\x80\0\0\0",
                     b"\x01A\x80\0\0\0"]:
            with self.subTest(data=data),self.assertRaises(ValueError):
                event_storage.unpack(data,1)
