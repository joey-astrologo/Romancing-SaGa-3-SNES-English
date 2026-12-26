import json
import re
import unittest
from tools import savory_check as proof

s=proof.s


class Savory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=s.parent()

    def test_script_and_controls(self):
        cart=s.build(self.base)
        info=s.event(self.base)
        self.assertEqual(s.r.sha(cart),proof.SHA)
        self.assertEqual(set(info['events']),{0x46b,0x46c,0x46d})
        self.assertEqual(len(set(info['marks'])),293)
        self.assertEqual(cart[0x3b248e:0x3b26e5],self.base[0x3b248e:0x3b26e5])
        self.assertEqual(cart[0x53fd19:0x540000],self.base[0x53fd19:0x540000])
        self.assertEqual(cart[0x53f064:0x53f0e0],self.base[0x53f064:0x53f0e0])
        begin,_=info['events'][0x46b]
        self.assertEqual(cart[begin:begin+6],s.h('333200046d4d'))
        choice=info['waits'][0x46b][5]
        self.assertEqual(cart[choice:choice+0x1d],self.base[0x3b2517:0x3b2534])
        for key,tail in ((0x46b,0x2587),(0x46c,0x2629),(0x46d,0x26d6)):
            end=info['events'][key][1]
            raw=self.base[0x3b0000+tail:s.NATIVE[key][1]]
            self.assertEqual(cart[end-len(raw):end],raw)
        self.assertEqual([cart[p:p+2]for p in info['delays']],[s.h('2b08')]*5)

    def test_sources_and_guards(self):
        self.assertEqual(len(s.RECORDS),20)
        self.assertEqual(set(s.RANGES)-set(s.RECORDS),{49224,49228})
        ledger=json.loads((s.r.WORK/'story-map/cumin/records.json').read_text())
        self.assertFalse(set(s.RECORDS)&{v[0]for e in ledger['events']for v in e['translated']})
        self.assertFalse(set(s.RECORDS)&(set(s.s.RECORDS)|set(s.previous.l.LINES)))
        for addr in (0x67a21c,0x67a50b,0x3b2517,0x3b2603,0x3d1488,0x3d1490,0x3d1dc0,s.s.p.BIT,
                     *[lo for lo,_ in s.NATIVE.values()],*[s.s.c.t.c.home.slot(n)for n in s.NATIVE],
                     *[addr for lo,hi,_ in s.REGIONS.values()for addr in (lo,hi-1)]):
            changed=bytearray(self.base)
            changed[addr]^=1
            with self.subTest(address=hex(addr)),self.assertRaises(ValueError):
                s.build(changed)

    def test_recordings(self):
        data=proof.verify()
        self.assertEqual(data,json.loads((proof.ROOT/'results.json').read_text()))
        self.assertEqual((data['frames'],data['extra'],data['windows'],data['pictures']),(464143,67800,160,304))
        self.assertEqual(len(data['assisted']),18)
        self.assertEqual(data['cold'][0]['holds'],[[2821,2841,2861,2881,2901],[2820,2841,2863,2884,2904]])
        self.assertEqual([(r['returned'],r['party'])for r in data['cold']],[(231694,[1,4,0]),(229254,[1,3,2])])
        html=proof.gallery(data)
        self.assertEqual(html,(proof.ROOT/'index.html').read_text())
        for url in re.findall(r'(?:src|href)="([^"]+)"',html):
            if url.startswith('#'):
                self.assertIn('id="'+url[1:]+'"',html)
            else:
                self.assertTrue((proof.ROOT/url.partition('#')[0]).is_file(),url)

    def test_menu_and_hold_rejections(self):
        im=proof.k.v.pixels(proof.ROOT/'trial/allow/t228376.png')
        with self.assertRaisesRegex(ValueError,'Ink mismatch'):
            proof.ink(im,*proof.plan('refuse','Luna')[1560][0])
        im=proof.k.v.pixels(proof.ROOT/'trial/refuse/t229645.png')
        with self.assertRaisesRegex(ValueError,'Ink mismatch'):
            proof.ink(im,*proof.plan('refuse','Luna')[2849][0])
