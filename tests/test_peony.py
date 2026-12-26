import json
import re
import unittest
from tools import peony_check as c

q=c.q


class ThroneCommands(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=q.parent()
        cls.cart=q.build(cls.base)

    def test_existing_rows_and_masks(self):
        self.assertEqual(q.r.sha(self.cart),q.SHA)
        self.assertEqual(self.cart[q.OLD:q.OLD+235],self.base[q.OLD:q.OLD+235])
        rows=list(q.ROW.iter_unpack(self.cart[q.TABLE+1:q.TABLE+271]))
        old=list(q.ROW.iter_unpack(self.base[q.OLD+1:q.OLD+235]))
        self.assertTrue(set(old).issubset(rows))
        self.assertEqual(len(rows),15)
        self.assertEqual(self.cart[q.TABLE+271:q.TABLE+275],bytes(4))
        novel=[row for row in rows if row not in old]
        self.assertEqual([(v[0],v[1],v[2],v[-1])for v in novel],
                         [(0x410,0x155b,0x404,1646),(0x2b8a,0x155b,0x804,1409)])
        for entry in novel:
            original=next(v for v in old if v[0]==entry[0])
            self.assertEqual(entry[2:-1],original[2:-1])
            self.assertEqual(original[1],0x154c)
            start=0x680000+entry[6]
            end=start+2*(entry[4]+1)
            self.assertEqual(self.cart[start:end],self.base[start:end])

    def test_reachable_and_terminated(self):
        used=[]
        for key,offset in enumerate(self.cart[q.LOOKUP:q.OLD]):
            if not offset:
                continue
            row=q.ROW.unpack_from(self.cart,q.TABLE+offset)
            self.assertEqual(key,row[0]%256)
            while int.from_bytes(self.cart[q.TABLE+offset:q.TABLE+offset+2],'little')==row[0]:
                used.append(offset)
                offset+=18
        self.assertEqual(sorted(used),list(range(1,271,18)))
        self.assertEqual(self.cart[q.LOOKUP+0x8a],235)
        self.assertEqual(self.cart[q.LOOKUP+0xd0],217)

    def test_reject_collision(self):
        for pc in [q.CODE+12,q.LOOKUP+16,q.OLD+4,q.TABLE,q.TABLE+279,q.TABLE-0x400000,
                   0x688900,0x68a410,0x3d0410,0x3d2b8a]:
            bad=bytearray(self.base)
            bad[pc]^=1
            with self.subTest(address=hex(pc)),self.assertRaises(ValueError):
                q.edits(bad)
        bad=bytearray(self.base)
        bad[0x1100:0x1104]=b'\xbf'+q.TABLE.to_bytes(3,'little')
        with self.assertRaisesRegex(ValueError,'Long reference'):
            q.edits(bad)

    def test_reject_rail_and_wrong_letters(self):
        with self.assertRaisesRegex(ValueError,'neighbouring pixels'):
            c.stationary(bytes(114688),bytes([1])+bytes(114687),False)
        with self.assertRaisesRegex(ValueError,'command rail'):
            c.stationary(bytes(114688),bytes(512*31)+b'X'+bytes(114687-512*31),False)
        with self.assertRaisesRegex(ValueError,'lettering'):
            c.stationary(bytes(114688),bytes(114688),False)

    def test_emulator_evidence(self):
        data=c.verify()
        self.assertEqual(data,json.loads((c.ROOT/'results.json').read_text()))
        self.assertEqual((data['frames'],data['visible'],data['windows']),(12479,1167,16))
        self.assertEqual((data['victory'],data['town'],data['khalid']['images']),(30977,34700,11137))
        self.assertEqual(len(data['clocks']),29)
        self.assertEqual(data['clocks']['estoc'],[-10,-22])
        self.assertEqual(data['clocks']['snake'],[-50,-50])
        self.assertTrue(all(data['clocks'][name]==[0,0]for name in c.peony_clock.ORIGINAL))
        page=c.gallery(data)
        self.assertEqual(page,(c.ROOT/'index.html').read_text())
        for url in re.findall(r'(?:href|src)="([^"]+)"',page):
            if url.startswith('#'):
                self.assertIn('id="'+url[1:]+'"',page)
            else:
                self.assertTrue((c.ROOT/url).is_file(),url)
