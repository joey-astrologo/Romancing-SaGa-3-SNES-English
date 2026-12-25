from unittest import TestCase,skipUnless
from tools import parsley_pub as p, parsley_pub_check as c


class SharedPub(TestCase):
    def test_width(self):
        self.assertEqual([max(map(p.a.batch.width,p.BANTER[s]))for s in p.PARTS],
                         [94]*4+[99,97,76,91])
        self.assertEqual([p.a.batch.width(s)for s in (p.SOLO,p.REPLY)],[111,105])

    @skipUnless((p.r.WORK/'rs3.sqlite').exists(),'Requires Japanese and Steam sources')
    def test_match(self):
        records=p.source()
        self.assertEqual(records[16101],[p.SOLO,'*pause'])
        self.assertEqual(records[16152][1::3],[' '.join(text)for text in p.BANTER.values()])
        self.assertEqual(records[16169],[''])
        self.assertEqual(records[16172],[p.REPLY])

    @skipUnless((p.gate.parent.FINAL/'test.sfc').exists(),'Requires Parsley')
    def test_overlay(self):
        base=p.parent()
        trial=p.build(base)
        info=p.event(base)
        self.assertEqual(p.r.sha(trial),p.SHA)
        self.assertEqual(info['events'],{0xb30:(0x535498,0x5354d0),0xb33:(0x535228,0x53535c),
                                         0xb34:(0x535158,0x53517d)})
        self.assertEqual(len(info['marks']),73)
        markers=p.pub.p.x.markers
        self.assertEqual(set(markers(trial))-set(info['marks']),set(markers(base)))
        self.assertTrue(all(trial[pc]==0 for _,pc in info['events'].values()))
        self.assertEqual(trial[0x535498:0x5354a8],base[0x3cc69e:0x3cc6ae])
        self.assertEqual(trial[0x3a0800:0x3d0000],base[0x3a0800:0x3d0000])
        self.assertEqual(trial[0x535db0:0x536fc3],base[0x535db0:0x536fc3])
        with self.assertRaises(ValueError):
            p.build(trial)

    @skipUnless((p.gate.parent.FINAL/'test.sfc').exists(),'Requires Parsley')
    def test_guard(self):
        base=p.parent()
        for loc in (0x535228,0x135158,0x5354d0,0x540a2b,0x540a93,0x3cc710,0x3cdeb4,
                    0x5365e7,0x3b490c,p.gate.TABLE+5*0xb34,p.gate.TABLE+5*0xbe0):
            changed=bytearray(base)
            changed[loc]^=1
            with self.subTest(loc=hex(loc)),self.assertRaises(ValueError):
                p.build(changed)
        changed=bytearray(base)
        changed[0x6ab100:0x6ab104]=bytes.fromhex('22 58 51 53')
        with self.assertRaisesRegex(ValueError,'long reference'):
            p.build(changed)

    @skipUnless((c.ROOT/'trial/7/field.tsv').exists(),'Requires Myules recordings')
    def test_recordings(self):
        base=p.parent()
        result=c.verify(c.ROOT,base,p.build(base))
        self.assertEqual((result['dispatch'],result['marks']),(229379,73))
        cases=result['cases']
        self.assertEqual(sum(v['photos']for v in cases.values()),52)
        self.assertEqual([cases[k]['pixels']for k in c.ROLES],[1546]*4+[1648,1302,846,856])
        self.assertEqual([cases[k]['ready'][1]-cases[k]['ready'][0]for k in c.ROLES],[11]*4+[20,15,0,0])
        self.assertEqual(cases['cold']['solo'],490)
        self.assertEqual(cases['cold']['ready'],[20987,20987])
        self.assertEqual(cases['two']['changed'],[])

    @skipUnless((c.ROOT/'trial/edges/20130/field.tsv').exists(),'Requires single-button recordings')
    def test_edges(self):
        base=p.parent()
        results=c.verify_edges(c.ROOT,base,p.build(base))
        self.assertEqual(len(results),12)
        self.assertEqual([min(t for t,u in results.items()if u[i]) for i in range(2)],[20109,20129])
