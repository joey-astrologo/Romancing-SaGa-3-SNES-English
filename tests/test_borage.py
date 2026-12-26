import json
import re
import unittest
from tools import borage_check as proof

b=proof.b


class Borage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=b.parent()

    def test_source_and_routing(self):
        image=b.build(self.base)
        self.assertEqual(b.r.sha(image),proof.SHA)
        info=b.event(self.base)
        self.assertEqual(info['events'],{0x44b:(0x53e418,0x53e4d3),0x44c:(0x53dd98,0x53dde3)})
        self.assertEqual(len(set(info['marks'])),38)
        self.assertEqual(image[0x3b1df8:0x3b1e46],self.base[0x3b1df8:0x3b1e46])
        self.assertEqual(image[0x67a50a:0x67a50c],self.base[0x67a50a:0x67a50c])
        ledger=json.loads((b.r.WORK/'story-map/cumin/records.json').read_text())
        self.assertFalse(set(b.RECORDS)&{v[0]for e in ledger['events']for v in e['translated']})
        for guard,(lo,end)in info['events'].items():
            src,stop=b.NATIVE[guard]
            size=len(b.PREFIX)+(guard==0x44c)
            self.assertEqual(image[lo:lo+size],self.base[src:src+size])
            self.assertEqual(image[end],0)
            self.assertFalse(ledger['events'][guard]['seen'])
            self.assertEqual(ledger['events'][guard]['leads'][0][0],b.RECORDS[guard-0x44b])

    def test_occupied_storage(self):
        for addr in (0x67a21c,0x67a50b,0x3b1df8,0x3b1e22,0x3b1e23,0x3b1e45,0x3d1480,0x3d14b0,b.s.p.BIT,
                     *[b.s.c.t.c.home.slot(n)for n in b.NATIVE],
                     *[addr for lo,hi,_ in b.REGIONS.values()for addr in (lo,hi-1)]):
            changed=bytearray(self.base)
            changed[addr]^=1
            with self.subTest(address=hex(addr)),self.assertRaises(ValueError):
                b.build(changed)
        changed=bytearray(self.base)
        changed[0x1000:0x1004]=bytes.fromhex('2218e453')
        with self.assertRaisesRegex(ValueError,'Occupied reference'):
            b.build(changed)

    def test_recordings(self):
        data=proof.verify()
        self.assertEqual(data,json.loads((proof.ROOT/'results.json').read_text()))
        self.assertEqual((data['frames'],data['extra'],len(data['assisted'])),(543830,7384,13))
        self.assertEqual([r['returned']for r in data['cold']],[135664,135637,135964,135937])
        html=proof.gallery(data)
        self.assertEqual(html,(proof.ROOT/'index.html').read_text())
        for url in re.findall(r'(?:src|href)="([^"]+)"',html):
            if url.startswith('#'):
                self.assertIn('id="'+url[1:]+'"',html)
            else:
                self.assertTrue((proof.ROOT/url.partition('#')[0]).is_file(),url)

    def test_name_and_arrow_rejections(self):
        d=proof.ROOT/'assisted/trial/6'
        with self.assertRaisesRegex(ValueError,'Different lettering'):
            proof.lettering(d/'WWWWWWWW',0x44b,135630,0,'WWWWWWWW')
        stock,typed=[proof.q.k.v.pixels(d/n/'t135630.png')for n in ('stock','typed')]
        typed.putpixel((17,33),(0,0,0))
        with self.assertRaisesRegex(ValueError,'Unexpected difference'):
            proof.compare_spelling(stock,typed)
