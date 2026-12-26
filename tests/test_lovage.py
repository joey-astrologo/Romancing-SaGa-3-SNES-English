import json
import re
import unittest
from tools import lovage_check as proof

l=proof.l


class Lovage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=l.parent()

    def test_script_controls(self):
        info=l.event(self.base)
        cart=l.build(self.base)
        self.assertEqual(l.r.sha(cart),proof.SHA)
        self.assertEqual(len(set(info['marks'])),149)
        self.assertEqual(set(info['events']),{0x474,0x475})
        self.assertEqual(set(l.LINES),{49492,49499,49509,49514,49517,49526,49536})
        self.assertEqual(cart[0x3b26e5:0x3b2903],self.base[0x3b26e5:0x3b2903])
        begin,end=info['events'][0x474]
        self.assertEqual(cart[begin:begin+16],self.base[0x3b2847:0x3b2857])
        a,b=info['motion']
        self.assertEqual(cart[a:a+8],l.h('4800038072011720'))
        self.assertEqual(cart[b-6:b+8],l.h('4e01504e0150480003ff4d001720'))
        self.assertEqual(len([m for m in info['marks']if a<m<b]),2)
        self.assertEqual(cart[info['waits'][0x474][6]:][:5],l.h('2c24047028'))
        self.assertEqual(cart[end-1],0x2c)
        self.assertEqual(len(info['waits'][0x474]),9)
        ledger=json.loads((l.r.WORK/'story-map/cumin/records.json').read_text())
        self.assertFalse(set(l.LINES)&{v[0]for e in ledger['events']for v in e['translated']})
        self.assertFalse(set(l.LINES)&set(l.s.RECORDS))

    def test_guards(self):
        for addr in (l.START,l.STOP-1,0x67a21c,0x67a50b,0x3b28b0,0x3b28bd,l.s.p.BIT+0x76a,
                     *[lo for lo,_ in l.NATIVE.values()],*[l.s.c.t.c.home.slot(n)for n in l.NATIVE]):
            changed=bytearray(self.base)
            changed[addr]^=1
            with self.subTest(address=hex(addr)),self.assertRaises(ValueError):
                l.build(changed)

    def test_power_on_and_branches(self):
        data=proof.verify()
        self.assertEqual(data,json.loads((proof.ROOT/'results.json').read_text()))
        self.assertEqual((data['frames'],data['windows'],data['pictures']),(234527,19,52))
        self.assertEqual(data['step'],[136,136,138,140,142,144,144,144])
        self.assertEqual([x['events'][-1]for x in data['branches']],['475','475','472'])
        self.assertEqual(data['deltas'],[26,26,0,0,26,26,26,26,62])
        html=proof.gallery(data)
        self.assertEqual(html,(proof.ROOT/'index.html').read_text())
        for url in re.findall(r'(?:src|href)="([^"]+)"',html):
            if url.startswith('#'):
                self.assertIn('id="'+url[1:]+'"',html)
            else:
                self.assertTrue((proof.ROOT/url).is_file(),url)

    def test_gameplay_comparison(self):
        row=(proof.ROOT/'branches/trial/2c1110/field.tsv').read_text().splitlines()[0].split()
        for i in (*range(5),*range(7,13)):
            changed=row.copy()
            changed[i]='different'
            with self.subTest(column=i),self.assertRaisesRegex(ValueError,'Field change'):
                proof.gameplay([row],[changed])
