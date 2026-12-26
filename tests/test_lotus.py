import json
import re
import unittest
from tools import lotus_check as c

q=c.q


class Reunion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=q.parent()

    def test_reader(self):
        info=q.event(self.base)
        cart=q.build(self.base)
        self.assertEqual(q.r.sha(cart),c.SHA)
        self.assertEqual(info['events'],{0x414:(q.START,0x53922c)})
        self.assertEqual([f'{v:06X}'for v in info['waits']],list(c.ENGLISH))
        self.assertEqual(cart[0x539202:0x53920d],q.h('4000040b394000050b392c'))
        self.assertEqual(list(info['calls'].values()),[7,4,0xfd,0x30])
        self.assertEqual([cart[k-2:k].hex()for k in info['calls']],['3900','4a04','4afd','4a30'])
        self.assertEqual(cart[q.LO:q.HI],self.base[q.LO:q.HI])
        self.assertEqual([i for i in range(q.START,q.END)if cart[q.MASK+(i-q.START)//8]&(1<<(i%8))],info['marks'])
        ledger=json.loads((c.r.WORK/'story-map/cumin/records.json').read_text())
        self.assertFalse(set(q.RECORDS)&{v[0]for e in ledger['events']for v in e['translated']})
        self.assertFalse(ledger['events'][0x414]['translated'])

    def test_collisions(self):
        for at in [q.SLOT,q.MASK,q.LO,q.HI-1,0x67e087,0x5d6020,0x67a220,0x3d14b8,*(a for a,b,s in q.AREAS)]:
            bad=bytearray(self.base)
            bad[at]^=1
            with self.subTest(address=hex(at)),self.assertRaises(ValueError):
                q.event(bad)
        bad=bytearray(self.base)
        bad[0x1000:0x1004]=q.h('22')+q.START.to_bytes(3,'little')
        with self.assertRaisesRegex(ValueError,'Long reference'):
            q.event(bad)

    def test_live_name(self):
        dirs=c.ROOT/'trial'
        for tick in (18730,18860,19010,19160):
            self.assertEqual((dirs/f'normal/t{tick}.png').read_bytes(),(dirs/f'Katarina/t{tick}.png').read_bytes())
        with self.assertRaisesRegex(ValueError,'Wrong reunion lettering'):
            c.ink(dirs/'I/t18860.png',0,'Katarina')
        with self.assertRaisesRegex(ValueError,'Wrong reunion lettering'):
            c.ink(c.ROOT/'control/normal/t19760.png',6,'Katarina')

    def test_party_and_wait(self):
        rows=[v.split()for v in(c.ROOT/'trial/hold/field.tsv').read_text().splitlines()]
        broken=[v.copy()for v in rows]
        broken[19819-c.t.LO][5]='53920D'
        with self.assertRaisesRegex(ValueError,'Changed manual pause'):
            c.timing(broken,c.t.schedule('hold')[3],True,'hold')
        broken[19815-c.t.LO][12]='changed'
        with self.assertRaisesRegex(ValueError,'Changed play'):
            c.gameplay(rows,broken)

    def test_recordings(self):
        data=c.verify()
        self.assertEqual(data,json.loads((c.ROOT/'results.json').read_text()))
        self.assertEqual((data['frames'],data['screens'],data['town']),(30385,63,34700))
        self.assertEqual([v['finalWait']for v in data['meetings'][:3]],[102,27,702])
        page=c.gallery(data)
        self.assertEqual(page,(c.ROOT/'index.html').read_text())
        for url in re.findall(r'(?:href|src)="([^"]+)"',page):
            if url.startswith('#'):
                self.assertIn('id="'+url[1:]+'"',page)
            else:
                self.assertTrue((c.ROOT/url).is_file(),url)
