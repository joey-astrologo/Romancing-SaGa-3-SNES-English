from unittest import TestCase, skipUnless
from tools import oregano_escape as e, oregano_escape_town as walk


PAIRED=e.ROOT/'paired'
SHA='22282c2508aab627b3519f1960995654eb1353d403852365aa9a394f78a5b64b'


class Rescue(TestCase):
    def test_layout(self):
        self.assertEqual(len(e.panels()),14)
        self.assertEqual(len(e.FAST),14)
        self.assertEqual(len(e.JP),len(e.LABELS))
        self.assertEqual(e.plan('control')[0],e.plan('trial')[0])
        self.assertEqual(walk.town(),{12293:8,12294:8,12295:8,12296:8,
                                     12299:None,12300:None,12301:None,12302:None})
        for n,parts in e.PAGES.items():
            for rows in parts:
                self.assertLessEqual(len(rows),3)
                for line in rows:
                    self.assertLessEqual(e.a.batch.width(line.replace('Katarina','WWWWWWWW')),
                                         208 if n==62887 else 128)

    @skipUnless((e.r.WORK/'rs3.sqlite').exists(),'Requires Steam and original cartridge')
    def test_match(self):
        records=e.source()
        self.assertEqual(list(records),[62844,62864,62874,62887,62914,62928,62932,62942,62949,62972])
        self.assertEqual([r['start']for r in records.values()],
                         [0x3b0cf5,0x3b0d21,0x3b0d39,0x3b0d5a,0x3b0dbc,
                          0x3b0dd2,0x3b0dda,0x3b0df4,0x3b0e09,0x3b0e30])
        self.assertIn('Lord Mikhail',''.join(records[62972]['en']))
        self.assertEqual(sum(''.join(r['en']).count('*pause')for r in records.values()),16)

    @skipUnless((e.o.FINAL/'test.sfc').exists(),'Requires Oregano')
    def test_guard(self):
        b=e.o.read()
        for pos in (e.SLOT,e.SLOT+5,e.START,e.END-1,0x3b0e28,0x67a206,0x67a50a,0x67cb48,
                    0x67a8e0,0x67a9bf,0x67e080,0x67e83f,0x67a8df,0x3d14b8):
            trial=bytearray(b)
            trial[pos]^=1
            with self.subTest(pc=hex(pos)),self.assertRaises(ValueError):
                e.guard(trial,0x67cb48)
        with self.assertRaises(ValueError):
            e.apply(e.apply(b))

    @skipUnless((e.o.FINAL/'test.sfc').exists(),'Requires Oregano')
    def test_overlay(self):
        b=e.o.read()
        info=e.event(b)
        cart=e.apply(b)
        self.assertEqual(e.r.sha(cart),SHA)
        self.assertEqual(info['events'],{0x412:(0x53d000,0x53d396),0x413:(0x53d397,0x53d463)})
        self.assertEqual(list(info['calls'].values()),[7,5,0x30,6,0x30,5])
        self.assertEqual(cart[e.SLOT:e.SLOT+10].hex(),'00d05396d397d35363d4')
        self.assertEqual(cart[e.START:e.START+10].hex(),'34a701041334a7020413')
        self.assertEqual(cart[0x53d38f:0x53d396].hex(),'4f2736b20f0b59')
        self.assertTrue(all(cart[pc]==0x2c for _,_,pc in info['waits']))
        self.assertEqual(cart[0x67a500:0x67a50a],b[0x67a500:0x67a50a])
        self.assertEqual(cart[0x67a50a:0x67a50e].hex(),'63d496d3')
        self.assertEqual(cart[0x67a206],10)
        self.assertEqual(cart[0x67a9c0:0x67ab60],b[0x67a9c0:0x67ab60])
        self.assertEqual(cart[e.NATIVE[0]:e.NATIVE[-1]],b[e.NATIVE[0]:e.NATIVE[-1]])
        self.assertEqual(len(info['marks']),202)
        self.assertEqual([pc for pc in range(0x53c9b2,e.END)
                          if cart[0x67a600+(pc-0x53b900)//8]&(1<<(pc%8))],info['marks'])

    @skipUnless((PAIRED/'key2/katarina/field.tsv').exists(),'Requires prison captures')
    def test_playback(self):
        b=e.o.read()
        results=e.verify(PAIRED,b,e.apply(b))
        cases=results['cases']
        self.assertEqual(results['pictures'],174)
        self.assertEqual([sum(c[k]for c in cases.values())for k in ('ink','gaps')],[312,35])
        self.assertEqual([cases[k]['handoff']for k in ('trial','slow','key1','key2')],
                         [11824,12944,11123,11124])

    @skipUnless((walk.ROOT/'trial/trace.tsv').exists(),'Requires settlement walk')
    def test_myules(self):
        b=e.o.read()
        self.assertEqual(walk.verify(walk.ROOT,b,e.apply(b)),dict(ticks=34700,party=23578,clock=7,
                         pictures=13,restore=11822,contact=19651,identical=11410))
