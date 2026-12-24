"""Check Ridge composition and the independent direct event directory."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import event_direct as direct, event_bank, latest, regression as r, relay_build
from tools import ridge_build, selector, storage, summit_build


class RidgeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.harbor = summit_build.harbor_build.build()
        cls.parent = summit_build.build(cls.harbor)
        cls.trial = ridge_build.build(cls.parent)

    def test_combined_cartridge(self):
        rom,image,report,_,rows,markers = self.trial
        self.assertEqual(r.sha(image),"2e9a7ff73490431111af48443bb2162258f148595a970a56b94e6aa726cb88ba")
        self.assertEqual(report["ridge_parent"],"3a8c7ffc715f45e2b5e79e25866123cd9bf853445f5959defc188c02d1ec7b54")
        self.assertEqual((report["passages"],len(rows),len(markers)),(109,52,1373))
        self.assertEqual(len(image),4*1024*1024)
        self.assertEqual(image[0x3D1480:0x3D14C0],rom[0x3D1480:0x3D14C0])
        self.assertEqual(sum(image)&65535,int.from_bytes(image[0xffde:0xffe0],"little"))
        self.assertEqual(relay_build.capacity(self.trial),
                         dict(bytes=3726,largest=1536,spans=7,directory_slots=21,before_camp=806))
        with self.assertRaisesRegex(ValueError,"Summit"):
            ridge_build.build(self.harbor)

    def test_room_backdrop_is_reserved(self):
        rom,image,report,*_ = self.trial
        a,b = storage.ROOM_4C0
        self.assertEqual(rom[a:b],b"\xff"*391)
        self.assertEqual(image[a:b],rom[a:b])
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            free = storage.runs(rom,storage.reserved(db,rom,report),minimum=1)
        self.assertFalse(any(x<b and a<y for x,y in free))

    def test_menu_boundaries(self):
        rom,image,report,*_ = self.parent
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            free = storage.runs(rom,storage.reserved(db,rom,report),minimum=5)
        for module in ridge_build.MODULES:
            control = ridge_build.control(self.parent,self.trial,module)
            self.assertEqual(module.apply(control),self.trial[1])
            for pos,data in module.edits(image):
                self.assertEqual(control[pos:pos+len(data)],image[pos:pos+len(data)])
                if pos in module.REPLACEMENTS:
                    self.assertEqual(r.sha(image[pos:pos+len(data)]),module.REPLACEMENTS[pos])
                elif pos!=0x54629:
                    self.assertTrue(any(a<=pos and pos+len(data)<=b for a,b in free),hex(pos))

    def test_private_export(self):
        from tools import ridge_preview
        with TemporaryDirectory() as tmp,patch.object(latest,"DEST",Path(tmp)):
            save = Path(tmp)/"RS3-English-Ridge.srm"
            save.write_bytes(b"playtest")
            ridge_preview.publish(self.trial)
            ips = (Path(tmp)/ridge_preview.IPS).read_bytes()
            self.assertEqual(r.sha(ips),"f2bfac7c6733f96f90f9e61369556f4b166df91ca0db0309ba11a9d103849410")
            self.assertEqual(latest.apply(self.trial[0],ips),self.trial[1])
            self.assertEqual(save.read_bytes(),b"playtest")

    def test_direct_trial(self):
        cart,spans,_ = direct.relocate(self.harbor)
        self.assertEqual(len(cart),8388608)
        self.assertEqual(r.sha(cart),"07d43f12c7a42b18512a681dc1fb08c347c509073b2a54340ba0897da4a9a432")
        for pos in (0xffde,0x40ffde):
            self.assertEqual(int.from_bytes(cart[pos:pos+2],"little"),sum(cart)&65535)
        rows = {n:(lo,hi) for n,lo,hi in self.harbor[4]}
        self.assertEqual(set(spans),set(event_bank.EVENTS))
        for n in range(selector.COUNT):
            offset = direct.directory.TABLE+n*5
            if n not in rows:
                self.assertEqual(cart[offset:offset+5],bytes(5))
                continue
            a,b = rows[n]
            bank = 0x42 if n in spans else 0xc0+(a>>16)
            self.assertEqual(direct.SLOT.unpack_from(cart,offset),(a&65535,bank,b&65535))


class DirectIndex(unittest.TestCase):
    def test_full_table(self):
        rows = direct.stress_rows()
        data = direct.table(rows,{})
        self.assertEqual(len(data),15360)
        self.assertLessEqual(direct.directory.TABLE+len(data),event_bank.BITMAP)
        for n,(a,bank,b) in enumerate(direct.SLOT.iter_unpack(data)):
            self.assertEqual((a,bank,b),(n*16,0xd1,n*16+1+n%13))

    def test_stale_and_invalid_rows(self):
        rows = [(0,0x123400,0x123410)]
        for invalid in (rows*2,[(3072,1,2)],[(1,65535,65536)],[(0,1,1)]):
            with self.assertRaises(ValueError):
                direct.table(invalid,{})
        for bad in ({0:(1,2)},{1:(0xd23400,0xd23410)}):
            with self.assertRaises(ValueError):
                direct.table(rows,bad)
