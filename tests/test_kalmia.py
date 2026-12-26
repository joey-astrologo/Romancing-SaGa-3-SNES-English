import json
import unittest

from tools import field_progress, kalmia_check as c

k,t=c.k,c.t


class Kalmia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=k.parent()
        cls.cart=k.build(cls.base)
        cls.info=k.event(cls.base)

    def test_records(self):
        ledger=json.loads((k.r.WORK/'story-map/cumin/records.json').read_text())
        prev=field_progress.Coverage.from_tracker(ledger)
        self.assertEqual(set(k.LINES)&prev.records,{79830,79835,79912,79917,79928,80126,80215})
        self.assertEqual(set(k.NATIVE)&prev.scripts,{0x636,0x637})
        self.assertEqual(len(k.LINES),23)
        self.assertEqual(len(self.info['voices']),16)
        self.assertEqual({key for key,lines in self.info['voices'].items()if len(lines)==2},
                         {(79842,1),(79842,2)})
        self.assertEqual(self.info['voices'][80272,6],(("Let's earn",'some applause!'),))
        self.assertEqual(len(self.info['pages'][79761]),3)
        self.assertEqual(sum(n==79761 for n,_ in self.info['pauses']),3)
        self.assertEqual(sum(n==80162 for n,_ in self.info['pauses']),1)

    def test_addressing(self):
        self.assertEqual(k.r.sha(self.cart),t.SHA)
        self.assertEqual(self.info['events'],{0x636:(0x55dc38,0x55ea2f),0x637:(0x55f158,0x55f56a)})
        self.assertEqual(self.cart[0x67a21a:0x67a21c],k.h('d0d4'))
        self.assertEqual(self.cart[0x67a1f0:0x67a1f8],k.h('bf00a06c5c1f5841'))
        self.assertEqual(0x67a21c-44,0x67a1f0)
        marks=[n for n in range(k.FIRST,k.LIMIT)if self.cart[k.TABLE+(n-k.FIRST)//8]&(1<<(n%8))]
        self.assertEqual(marks,self.info['marks'])
        self.assertEqual(len(marks),705)
        for n,(lo,hi)in k.NATIVE.items():
            self.assertEqual(self.cart[lo:hi],self.base[lo:hi])
            new_lo,new_hi=self.info['events'][n]
            self.assertEqual(k.f.event_direct.SLOT.unpack_from(self.cart,k.f.slot(n)),
                             (new_lo&65535,0x55,new_hi&65535))
        for lo,hi in [(0x21aa00,0x21aff5),(0x437724,0x4378dd),(0x3bbd94,0x3bbe13)]:
            self.assertEqual(self.cart[lo:hi],self.base[lo:hi])
        self.assertEqual(self.cart[0x55f56a-0x7f:0x55f56a],self.base[0x3bbd94:0x3bbe13])

    def test_boundaries(self):
        self.assertEqual(k.LENGTH,2152)
        bits=dict(k.extension([k.FIRST,k.LIMIT-1]))[k.TABLE]
        self.assertEqual(bits,b'\x01'+bytes(k.LENGTH-2)+b'\x20')
        for positions in ([k.FIRST-1],[k.LIMIT],[k.FIRST,k.FIRST]):
            with self.assertRaisesRegex(ValueError,'Out of bounds'):
                k.extension(positions)

    def test_collisions(self):
        for pos in (0x384fcf,0x3bb7fe,0x21aa00,0x437724,k.f.slot(0x637),0x67a21b,0x67a50a,0x54200c,
                    *(v for a,b in k.REGIONS for v in (a,a-0x400000,b-1))):
            bad=bytearray(self.base)
            bad[pos]^=1
            with self.subTest(address=hex(pos)),self.assertRaises(ValueError):
                k.guard(bad)
        for pos in (0x3c81ce,0x7c81d2):
            bad=bytearray(self.base)
            bad[pos]^=1
            with self.assertRaisesRegex(ValueError,'9F3 literal'):
                k.guard(bad)
        bad=bytearray(self.base)
        bad[0x1000:0x1004]=k.h('afaee855')
        with self.assertRaisesRegex(ValueError,'Long reference'):
            k.guard(bad)
        bad=bytearray(self.base)
        k.f.event_direct.SLOT.pack_into(bad,k.f.slot(0x14),0xe700,0x55,0xe980)
        with self.assertRaisesRegex(ValueError,'high 55 script'):
            k.guard(bad)

    def test_ink(self):
        self.assertEqual(c.wrap_regression(),9)
        with self.assertRaisesRegex(ValueError,'Unexpected Robin ink'):
            c.ink(k.ROOT/'v3/t42890.png',42890,self.info)
        with self.assertRaisesRegex(ValueError,'Unexpected Robin ink'):
            c.ink(t.ROOT/'trial/t42660.png',42660,self.info,7)
        self.assertEqual(c.gallery(),(t.ROOT/'index.html').read_text())

    def test_routes(self):
        report=c.verify()
        self.assertEqual((report['pairs'],report['frames'],report['ink'],report['pulses']),(10,124070,52,6))
        self.assertEqual(report['probes'],[473605,12288])
        self.assertEqual(report['records'],list(k.LINES))
        samples=(t.ROOT/'trial/field.tsv').read_text().splitlines()[50200].split()
        for i in (2,3,4,7,9,10,11,12):
            bad=samples.copy()
            bad[i]='!'
            with self.subTest(column=i),self.assertRaises(ValueError):
                c.gameplay([samples],[bad])


if __name__=='__main__':
    unittest.main()
