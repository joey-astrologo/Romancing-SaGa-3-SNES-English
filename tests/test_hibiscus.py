import json
import re
import unittest
from tools import hibiscus as h,hibiscus_check as proof,hibiscus_join as joined


class Hibiscus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=h.parent()
        cls.info=h.event(cls.base)
        cls.image=h.build(cls.base)

    def test_sources_and_ranges(self):
        self.assertEqual(h.r.sha(self.image),h.SHA)
        self.assertEqual(len(set(h.RECORDS)),26)
        self.assertEqual(set(self.info['events']),set(h.NATIVE))
        self.assertEqual(len(set(self.info['marks'])),84)
        ledger=json.loads((h.r.WORK/'story-map/cumin/records.json').read_text())
        self.assertFalse(set(h.RECORDS+h.FORMATS)&{line[0]for row in ledger['events']for line in row['translated']})
        for k,(lo,hi)in h.NATIVE.items():
            self.assertEqual(self.image[lo:hi],self.base[lo:hi])
            a,b=self.info['events'][k]
            self.assertEqual(h.g.engine.event_direct.SLOT.unpack_from(self.image,h.g.home.slot(k)),
                             (a&65535,0x53,b&65535))
        for k in h.LABELS:
            lo,hi=self.info['events'][k]
            data=self.image[lo:hi]
            for n in h.THRESHOLDS:
                start=data.index(bytes([0x4f,0x21,h.LEVELS[k],n,0x4e]))
                self.assertEqual(data[start+5+data[start+5]],0x2e)
        # Leave both native formatters and event dispatch unchanged.
        self.assertEqual(self.base[:0xffdc]+self.base[0xffe0:0x40000],
                         self.image[:0xffdc]+self.image[0xffe0:0x40000])
        self.assertEqual(self.base[0x536f80:0x536fbd],self.image[0x536f80:0x536fbd])
        self.assertEqual(self.image[0x536fbd:0x536fc1],h.h('5cf0315d'))
        self.assertEqual(self.image[0x5d31f0:0x5d3204],h.h('c91309 d004 5c00d96b 8a d003 4c9880 e220 4c7480'))
        self.assertEqual(self.image[0x537a00:0x537a05],h.h('a200008024'))
        self.assertEqual(self.image[0x537a26:0x537a29],h.h('a20500'))
        self.assertEqual(self.base[0x5d8074:0x5d80d0],self.image[0x5d8074:0x5d80d0])

    def test_guards(self):
        for address in (0x536fbd,0x5d31f0,0x5dcf30,0x533268,0x6bd900,0x54064d):
            image=bytearray(self.base)
            image[address]^=1
            with self.assertRaisesRegex(ValueError,'Iris parent'):
                h.event(image)
        with self.assertRaisesRegex(ValueError,'pitch'):
            h.event(self.base,10)
        image=bytearray(self.base)
        image[0x3c5977]^=1
        with self.assertRaisesRegex(ValueError,'condition'):
            h.source(image)

    def test_glyph_and_value_guards(self):
        sample=proof.ROOT/'trial/funds-1200000000'
        screen=proof.previous.pixels(sample/'t136795.png')
        after=(sample/'w136795.bin').read_bytes()
        before=(proof.ROOT/'control/funds-1200000000/w136795.bin').read_bytes()
        amount,scale=proof.readout(before,after)
        self.assertEqual(proof.panel(screen,after,amount,scale,8)[0],'1,200 million aurums')
        screen.putpixel((96,195),(255,255,255))
        with self.assertRaisesRegex(ValueError,'ink'):
            proof.panel(screen,after,amount,scale,8)
        altered=bytearray(after)
        altered[0xd56e]^=1
        with self.assertRaisesRegex(ValueError,'source digits'):
            proof.readout(before,altered)

    def test_screen_evidence(self):
        data=proof.verify()
        self.assertEqual(data,json.loads((proof.ROOT/'results.json').read_text()))
        self.assertEqual((data['screens'],data['frames'],data['draws']),(121,43260,54))
        self.assertEqual(len(data['comparison']),7)
        rows={line['name']:line for line in data['cases']}
        self.assertEqual(sum(bool(line.get('accepted'))for line in rows.values()),11)
        for amount,text in [(1,'1 aurum'),(50000,'40,000 aurums'),(50001,'50,000 aurums'),
                            (100000000,'99,990,000 aurums'),(100010000,'100,000,000 aurums'),
                            (4294967295,'4,200 million aurums')]:
            self.assertEqual(rows[f'funds-{amount}']['text'],text)
        html=(proof.ROOT/'index.html').read_text()
        for url in re.findall(r'(?:src|href)="([^"]+)"',html):
            if url.startswith('#'):
                self.assertIn('id="'+url[1:]+'"',html)
            else:
                self.assertTrue((proof.ROOT/url).is_file(),url)

    def test_combined(self):
        report=joined.verify()
        self.assertEqual(report['sha256'],joined.SHA)
        self.assertEqual(report['timing'],54350)
        self.assertEqual((report['assisted'],report['frames'],report['screens']),(53,43260,121))
