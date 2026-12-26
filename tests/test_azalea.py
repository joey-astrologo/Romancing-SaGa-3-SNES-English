import json
import re
import unittest
from tools import azalea_check as c

a=c.a


class LastAttacker(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=a.parent()
        cls.cart=a.build(cls.base)

    def test_cartridge(self):
        self.assertEqual(a.r.sha(self.cart),c.SHA)
        self.assertEqual(self.cart[0x3eb6f8:0x3eb6fc],a.h('2200e162'))
        self.assertEqual(self.cart[0x3d0000:0x3e0000],self.base[0x3d0000:0x3e0000])
        self.assertEqual(self.cart[0x62e570:0x62e580],a.h('fc85fc86')*4)
        for i,name in enumerate(a.NAMES):
            n=len(self.cart[0x3d1480+i*8:0x3d1488+i*8].rstrip(b'P'))
            reveal=a.steps(self.cart,i)
            self.assertEqual(reveal[n-1],len(name))
            self.assertTrue(all(x<y for x,y in zip(reveal[:n],reveal[1:n])))
        self.assertEqual(c.text_at(0,'mikhail'),('Mi',''))
        self.assertEqual(c.text_at(63,'mikhail'),('Mikhail',''))
        self.assertEqual(c.text_at(64,'mikhail'),('Mikhail','is'))
        self.assertEqual(c.text_at(73,'mikhail'),('Mikhail',a.LINE))
        self.assertEqual(c.text_at(137,'mikhail'),('Mikhail',a.LINE))
        self.assertIsNone(c.text_at(138,'mikhail'))

    def test_occupied_and_foreign(self):
        for pc in [a.START,0x22e100,0x3eb6f8,0x2d1dc,0x3d9864,0x3d9b40,0x3d14a8,
                   0x3ff9a5,0x52de6,a.cartridge.TRIAL_MASKS,0x62ae00,0x62d6a0]:
            bad=bytearray(self.base)
            bad[pc]^=1
            with self.subTest(address=hex(pc)),self.assertRaises(ValueError):
                a.edits(bad)
        bad=bytearray(self.base)
        bad[0x1000:0x1004]=a.h('bf11ae62')
        with self.assertRaisesRegex(ValueError,'long reference'):
            a.edits(bad)

    def test_stray_ink(self):
        empty=bytes(114688)
        with self.assertRaisesRegex(ValueError,'outside'):
            c.window(empty,b'X'+empty[1:],None)
        with self.assertRaisesRegex(ValueError,'panel edge'):
            c.window(empty,empty[:31*512]+b'X'+empty[31*512+1:],('I',''))
        with self.assertRaisesRegex(ValueError,'lettering'):
            c.window(empty,empty[:32*512+80]+c.INK+empty[32*512+82:],('I',''))

    def test_shared_replays(self):
        data=c.verify()
        self.assertEqual(data,json.loads((c.ROOT/'results.json').read_text()))
        self.assertEqual((data['frames'],data['katarina'],data['khalid'],data['town']),(20930,30977,76480,34700))
        self.assertEqual(data['actors'],dict(mikhail=138,khalid=138,katarina=138,wide=142,short=135,mixed=138,typed=142))
        page=c.gallery(data)
        self.assertEqual(page,(c.ROOT/'index.html').read_text())
        for link in re.findall(r'(?:src|href)="([^"]+)"',page):
            self.assertTrue(('id="'+link[1:]+'"'in page)if link.startswith('#')else (c.ROOT/link).is_file(),link)
