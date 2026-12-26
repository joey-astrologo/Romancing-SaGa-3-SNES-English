import json
import re
import unittest
from tools import lilac_check as c

q=c.q


class DungeonKey(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=q.parent()

    def test_reader(self):
        cart=q.build(self.base)
        self.assertEqual(q.r.sha(cart),c.SHA)
        info=q.event(self.base)
        self.assertEqual(info['events'],{0x40e:(0x53b120,0x53b194),0x40f:(0x53b195,0x53b1da),
                                         0x410:(0x53b1db,0x53b2ab),0x411:(0x53b2ac,0x53b315)})
        self.assertEqual(info['waits'],{0x40e:0x53b159,0x410:0x53b25e})
        self.assertEqual(cart[0x3b0000:0x3c0000],self.base[0x3b0000:0x3c0000])
        for k,(lo,hi)in q.NATIVE.items():
            a,b=info['events'][k]
            first,last,_=q.PAGES[q.RECORDS[k-0x40e]]
            prefix=self.base[lo:0x3b0000+first]
            suffix=self.base[0x3b0000+last:hi]
            self.assertEqual(cart[a:a+len(prefix)],prefix)
            self.assertEqual(cart[b-len(suffix):b],suffix)
        mark={pc for pc in range(q.START,q.END)if cart[q.marker.TABLE+(pc-q.marker.LOW)//8]&(1<<(pc%8))}
        self.assertEqual(len(mark),87)
        self.assertEqual(set(info['marks']),mark)
        ledger=json.loads((q.r.WORK/'story-map/cumin/records.json').read_text())
        self.assertFalse(set(q.RECORDS)&{v[0]for e in ledger['events']for v in e['translated']})
        self.assertFalse(any(ledger['events'][k]['translated']for k in q.NATIVE))

    def test_collisions(self):
        for a in [q.START,q.END-1,q.START-0x400000,0x3b0c4b,0x3b0ce4,q.marker.TABLE,
                  *(q.home.slot(k)for k in q.NATIVE)]:
            bad=bytearray(self.base)
            bad[a]^=1
            with self.subTest(address=hex(a)),self.assertRaises(ValueError):
                q.event(bad)
        bad=bytearray(self.base)
        bad[0x1000:0x1004]=bytes([0x22])+q.START.to_bytes(3,'little')
        with self.assertRaisesRegex(ValueError,'Occupied key reference'):
            q.event(bad)

    def test_original_buttons(self):
        self.assertEqual(c.t.adjusted(self.base),q.i.ordinary())
        self.assertEqual([j for j,(a,b)in enumerate(zip(c.t.adjusted(q.build(self.base)),q.i.ordinary()))if a!=b],
                         [12288,12289,12290,12291,12293,12294,12295,12296])

    def test_reject_false_placement_and_wrong_pause(self):
        d=c.ROOT/'trial/hide'
        samples=c.t.schedule('hide')[2]
        ram={n:(d/f'w{n}.bin').read_bytes()for n in samples}
        for n in (10720,10721,12062,12063):
            a=bytearray(ram[n])
            a[0xf4bd]^=1
            with self.assertRaisesRegex(ValueError,'Wrong key flag'):
                c.inventory({**ram,n:a},'hide',0,5924)
        rows=[v.split()for v in (d/'field.tsv').read_text().splitlines()]
        rows[11974][5]='53B25E'
        with self.assertRaisesRegex(ValueError,'Different dungeon wait'):
            c.timing(rows,0,True)
        with self.assertRaisesRegex(ValueError,'Wrong dungeon lettering'):
            c.ink(c.ROOT/'control/hide/t12111.png',5)

    def test_recordings(self):
        data=c.verify()
        self.assertEqual(data,json.loads((c.ROOT/'results.json').read_text()))
        self.assertEqual([x['end']for x in data['walks']],['04C','04F','04F','04C'])
        self.assertEqual((data['cold'],data['extra'],data['screens'],data['meeting']),(72964,26775,114,8350))
        page=c.gallery(data)
        self.assertEqual(page,(c.ROOT/'index.html').read_text())
        for url in re.findall(r'(?:href|src)="([^"]+)"',page):
            if url.startswith('#'):
                self.assertIn('id="'+url[1:]+'"',page)
            else:
                self.assertTrue((c.ROOT/url).is_file(),url)
