"""Rebuild the combined Summit and check both 4 MiB and disposable 8 MiB layouts."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import event_bank as bank, harbor_build, latest, regression as r, relay_build
from tools import selector, storage, summit_build, summit_preview, tech_more


class SummitTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = harbor_build.build()
        cls.trial = summit_build.build(cls.parent)
        cls.expanded,cls.spans,cls.moving = bank.relocate(cls.parent)

    def test_cartridge(self):
        rom,image,report,_,rows,markers = self.trial
        self.assertEqual(r.sha(image),"9555ba06888fe9bb929bd86f8cbfe4d70b90cb032d05844beaa29154658f3e5f")
        self.assertEqual(report["summit_parent"],"8cb2341be1fca0c4eca4a49249a6e80c1cf3939e412bdfc273d8ce1b8a9c9d0a")
        self.assertEqual((report["passages"],len(rows),len(markers)),(108,52,1313))
        self.assertEqual(len(image),4*1024*1024)
        self.assertEqual(image[0x3D1480:0x3D14C0],rom[0x3D1480:0x3D14C0])
        self.assertEqual(sum(image)&65535,int.from_bytes(image[0xFFDE:0xFFE0],"little"))
        self.assertEqual(relay_build.capacity(self.trial),
                         dict(bytes=3970,largest=1536,spans=7,directory_slots=21,before_camp=1050))

    def test_allocations_and_isolation(self):
        rom,image,report,*_ = self.parent
        with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            available = storage.runs(rom,storage.reserved(db,rom,report),minimum=5)
        for module in summit_build.MODULES:
            control = summit_build.control(self.parent,self.trial,module)
            self.assertEqual(module.apply(control),self.trial[1])
            for pos,data in module.edits(image):
                self.assertEqual(control[pos:pos+len(data)],image[pos:pos+len(data)])
                if pos in tech_more.REPLACEMENTS:
                    self.assertEqual(r.sha(image[pos:pos+len(data)]),tech_more.REPLACEMENTS[pos])
                elif len(data)>4:
                    self.assertTrue(any(a<=pos and pos+len(data)<=b for a,b in available),hex(pos))

    def test_export(self):
        with TemporaryDirectory() as tmp,patch.object(latest,"DEST",Path(tmp)):
            save = Path(tmp)/"RS3-English-Summit.srm"
            save.write_bytes(b"private")
            summit_preview.publish(self.trial)
            ips = (Path(tmp)/summit_preview.IPS).read_bytes()
            self.assertEqual(r.sha(ips),"f5be43571e84d49c40c6742656f89c3c53779bb739f1dad635724a42438db644")
            self.assertEqual(latest.apply(self.trial[0],ips),self.trial[1])
            self.assertEqual(save.read_bytes(),b"private")

    def test_expanded_directory_and_script_bytes(self):
        cart = self.expanded
        self.assertEqual(len(cart),8388608)
        self.assertEqual(r.sha(cart),"a8bb58a05bd8b747d902e303c656ecf953e34a98ecacf4197a5ea1bf9d48b40b")
        for pos in (0xffde,0x40ffde):
            self.assertEqual(int.from_bytes(cart[pos:pos+2],"little"),sum(cart)&65535)
        self.assertEqual(set(self.spans),{0x84C,0x510})
        for i,(n,a,b) in enumerate(sorted(self.parent[4])):
            p = bank.directory.TABLE+i*7
            key,lo,cpu,hi = selector.ROW.unpack_from(cart,p)
            self.assertEqual((key,lo,hi),(n,a&65535,b&65535))
            if n in self.spans:
                self.assertEqual(cpu,0x42)
                self.assertEqual(cart[a:b],b"\xff"*(b-a))
                self.assertEqual(cart[bank.BANK+lo:bank.BANK+hi],self.parent[1][a:b])
            else:
                self.assertEqual(cart[p:p+7],selector.encode([(n,a,b)]))
                self.assertEqual(cart[a:b],self.parent[1][a:b])

    def test_marker_ownership(self):
        self.assertEqual(len(self.moving),144)
        def offsets(pos,size):
            return {i for i in range(size*8) if self.expanded[pos+i//8] & (1<<(i%8))}
        self.assertEqual(offsets(bank.BITMAP,4096),{p-0xE10001 for p in self.moving})
        self.assertEqual(offsets(bank.mb.BITMAP,1024),
                         {p-0xE16001 for p in self.parent[5]-self.moving if 0xE16000<p<=0xE18000})

    def test_nested_pointer_bounds(self):
        for old,new in [(0xE16CF0,0x426CF0),(0xE16D03,0x426D03),(0xE16F82,0xE16F82),
                        (0xE169A2,0xE169A2),(0x7E60A0,0x7E60A0),(0xED6000,0xED6000)]:
            self.assertEqual(bank.move_cursor(old,self.spans),new)
        with self.assertRaisesRegex(ValueError,"final Harbor"):
            bank.relocate(self.trial)
