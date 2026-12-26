import json
import re
import unittest

from tools import dahlia_check as c, dahlia_fix as f


class OgrePanels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=f.d.parent()
        cls.cart=f.apply(cls.base)

    def test_guarded_b(self):
        self.assertEqual(f.d.r.sha(self.cart),f.SHA)
        self.assertEqual(f.d.r.sha(f.d.build(self.base,True)),f.REJECTED)
        self.assertEqual(self.cart[0x3d0000:0x3e0000],self.base[0x3d0000:0x3e0000])
        self.assertEqual(self.cart[0x618e80:0x619020],f.d.upper(True))
        self.assertEqual(self.cart[0x5eb100:0x5eb280],f.d.n.tiles(True))
        self.assertEqual(f.d.n.pixels(True)[:2],(60,(6,7)))

    def test_selector_and_fallback(self):
        self.assertEqual(self.cart[0x244d6:0x244df],bytes.fromhex('c900 fa 86aa 22804dea'))
        self.assertEqual(self.cart[0x2d6074:0x2d607a],bytes.fromhex('e90b c907 900e'))
        self.assertEqual([page for page in range(256)if (page-11)%256<7],list(range(11,18)))
        low=f.d.s.padding(168)+bytes.fromhex('18a566e2205cf1aafe')
        self.assertEqual(self.cart[0x618d50:0x618dd0].count(low),2)
        self.assertEqual(self.cart[0x618d50:0x618d53],bytes.fromhex('e0780b'))
        # The pre-correction high-byte test admitted both Lobo and Faye.
        self.assertEqual(0x12&0xe4,0)
        self.assertGreaterEqual(0x12-11,7)

    def test_occupied_changed_or_referenced(self):
        for address in (0x5ecb70,0x5eb27f,0x618d50,0x3d0b78,0x244d6,0x2d6074,0x6182cf,0x2a4d80):
            bad=bytearray(self.base)
            bad[address]^=1
            with self.subTest(pc=hex(address)),self.assertRaises(ValueError):
                f.edits(bad)
        for address,raw in [(0x1000,'22808e61'),(0x410000,'30b05e0100')]:
            bad=bytearray(self.base)
            bad[address:address+len(bytes.fromhex(raw))]=bytes.fromhex(raw)
            with self.assertRaises(ValueError):
                f.edits(bad)

    def test_reject_visual_or_source_damage(self):
        empty=bytes(114688)
        for offset,reason in ((0,'height'),(7*512,'right frame'),(7*512+86,'Broken side')):
            with self.assertRaisesRegex(ValueError,reason):
                c.image(empty,empty[:offset]+b'x'+empty[offset+1:],True)
        with self.assertRaisesRegex(ValueError,'grid'):
            c.source('fd0b80','fd0b7b','0105','0105')

    def test_evidence(self):
        data=c.verify()
        self.assertEqual(data,json.loads((c.ROOT/'results.json').read_text()))
        self.assertEqual((data['frames'],data['visible'],data['thomas']),(22124,1951,129416))
        self.assertEqual(data['mesen']['margins'],[6,7])
        self.assertEqual((data['fight']['end'],data['khalid']['end']),('B59','B69'))
        self.assertEqual(sum(data[key]['targets']+data[key]['attackers'] for key in c.COUNTS),56)
        page=(c.ROOT/'index.html').read_text()
        for link in re.findall(r'(?:src|href)="([^"]+)"',page):
            self.assertTrue((c.ROOT/link).is_file(),link)
