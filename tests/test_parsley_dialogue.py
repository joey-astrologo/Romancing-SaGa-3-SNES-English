from unittest import TestCase,skipUnless
from tools import parsley_dialogue as d,parsley_dialogue_check as c


class Gate(TestCase):
    def test_width(self):
        def cells(row):
            return (d.a.batch.width(row)+15)//16
        self.assertEqual([cells(row) for row in d.party.SPEECH+d.party.CHOICES+d.CHARGE],[9,8,9,7,8,7])
        self.assertEqual(sorted(c.DUTY[k][2]>>4 for k in c.DUTY if c.speaks(k)),list(range(8)))

    @skipUnless((d.r.WORK/'rs3.sqlite').exists(),'Requires Japanese and Steam sources')
    def test_match(self):
        self.assertEqual(d.source(),{50728:d.party.SPEECH,50735:d.party.CHOICES[:1],
                         50737:d.party.CHOICES[1:],52210:d.CHARGE})

    @skipUnless((d.parent.FINAL/'test.sfc').exists(),'Requires Parsley')
    def test_build(self):
        base=d.parent.read()
        self.assertEqual(d.r.sha(d.apply(base)),'e21b057681ff87839088f47e6a4900b78a40eec047ea9455ea45dfa68c848770')
        cart=d.build(base)
        self.assertEqual(d.r.sha(cart),c.SHA)
        self.assertEqual(cart[0x410000:0x414000],base[0x410000:0x414000])
        self.assertEqual(cart[0x3b3460:0x3b34a9],base[0x3b3460:0x3b34a9])
        self.assertEqual(cart[0x5363c0:0x536426],base[0x5363c0:0x536426])
        self.assertEqual(cart[0x536550:0x536d1c],base[0x536550:0x536d1c])
        self.assertEqual(cart[0x536e00:0x536fc3],base[0x536e00:0x536fc3])
        self.assertEqual(cart[0x53383b:0x53383f].hex(),'5c806d53')
        self.assertEqual([p for p in range(0x3b0800,0x3c0000)if cart[p]!=base[p]],
                         [0x3b1c57,0x3b1c58,0x3b3407,0x3b3408])
        marks=set(d.speakers(base)['marks'])
        self.assertEqual(len(marks),48)
        self.assertEqual(set(d.party.p.x.markers(cart)),set(d.party.p.x.markers(base))|marks)
        self.assertTrue(all(cart[p:p+2]==b'\x4b\0'and cart[q]==0 for p,q in d.SCRIPT.values()))
        with self.assertRaises(ValueError):
            d.build(cart)

    @skipUnless((d.parent.FINAL/'test.sfc').exists(),'Requires Parsley')
    def test_guard(self):
        base=d.parent.read()
        for at in (0x536430,0x536d98,0x540c8c,0x540da4,0x3b1c57,0x3b3407,
                   d.party.SLOT,d.party.gate.SLOT,0x3b3460,d.HANDLER,0x53383b,0x532d00):
            altered=bytearray(base)
            altered[at]^=1
            with self.subTest(pc=hex(at)),self.assertRaises(ValueError):
                d.build(altered)
        with self.assertRaises(ValueError):
            d.event(base,(0x495,))

    @skipUnless((c.ROOT/'flagF-trial/field.tsv').exists(),'Requires paired gate recordings')
    def test_playback(self):
        base=d.parent.read()
        result=c.verify(c.ROOT,base,d.build(base))
        self.assertEqual((result['transfer'],result['dispatch']),(1360,229379))
        cases=result['cases']
        self.assertEqual(len(cases),24)
        self.assertEqual(sum(x['photos']for x in cases.values()),68)
        self.assertEqual(cases['duty']['ink'],1024)
        self.assertEqual(cases['first']['ink']['talk'],[1021,0])
        self.assertEqual(cases['second']['ink']['selected'][0],1051)
        self.assertEqual(result['routes'],dict(route=dict(frames=137415,photos=68),
                                               walk=dict(frames=34700,photos=13)))
