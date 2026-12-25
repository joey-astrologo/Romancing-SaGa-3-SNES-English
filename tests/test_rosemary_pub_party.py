from unittest import TestCase,skipUnless
from tools import rosemary_pub_party as d, rosemary_pub_check as c


class Party(TestCase):
    def test_layout(self):
        text=d.REFUSALS[16146][0].strip()
        expected={(x+27,y)for x,y in d.latin.compose(text,d.a.batch.FONT)[0]}
        self.assertEqual(d.a.batch.decode(b''.join(d.center())),(expected,5))
        self.assertEqual((min(x for x,_ in expected),max(x for x,_ in expected)),(28,67))
        self.assertEqual(d.a.batch.width(d.CANCEL),108)
        self.assertEqual([i for slots in c.GROUPS.values()for i in slots],list(range(42)))

    @skipUnless((d.r.WORK/'rs3.sqlite').exists(),'Requires local dialogue')
    def test_source(self):
        names=d.source()
        self.assertEqual([s[2]for s in names[33:41]],list(c.c.third.ALIASES))
        self.assertEqual([s[2]for s in names if s[0] in (9,17)],['Young boy','Minstrel'])
        for i,raw,text in names:
            n=len(raw.rstrip(b'P'))
            self.assertLessEqual(d.a.batch.width(text),16*n)

    @skipUnless((d.rosemary.FINAL/'test.sfc').exists(),'Requires Rosemary')
    def test_build(self):
        base=d.parent()
        trial=d.build(base)
        self.assertEqual(d.r.sha(trial),'3a8fa6b25665a42ef1477af68619acccc52d31461e2f06131adb8109a52a424b')
        info=d.event(base)
        self.assertEqual(info['events'],{0xb2d:(0x5354d8,0x53552d),0xb32:(0x535360,0x53539b)})
        self.assertEqual(trial[0x535360:0x535382],base[0x3cc6dd:0x3cc6ff])
        self.assertEqual(trial[0x5354fc:0x53552d],base[0x3cc605:0x3cc636])
        self.assertEqual(trial[0x3a0800:0x3d0000],base[0x3a0800:0x3d0000])
        self.assertEqual(trial[0x537a16:0x537a1d],base[0x537a16:0x537a1d])
        self.assertEqual(trial[0x537a05:0x537a09],base[0x537a1d:0x537a21])
        self.assertEqual(trial[0x537a15],0xef)
        self.assertEqual(trial[0x537a1d:0x537a21].hex(),'5c001069')
        markers=d.p.pub.p.x.markers
        self.assertEqual(len(info['marks']),12)
        self.assertEqual(set(markers(trial)),set(markers(base))|set(info['marks']))

    @skipUnless((d.rosemary.FINAL/'test.sfc').exists(),'Requires Rosemary')
    def test_guards(self):
        b=d.parent()
        for i in (0x535360,0x1354d8,0x691100,0x291c88,0x537a06,0x537a1b,0x3cc601,
                  0x3cc63f,0x3d1588,0x540a6c,0x540a9b,d.p.gate.TABLE+5*0xb2e):
            changed=bytearray(b)
            changed[i]^=1
            with self.subTest(pos=hex(i)),self.assertRaises(ValueError):
                d.build(changed)
        changed=bytearray(b)
        changed[0x696800:0x696804]=bytes.fromhex('22 00 11 69')
        with self.assertRaisesRegex(ValueError,'long reference'):
            d.build(changed)

    @skipUnless((c.ROOT/'markers53/routes.bin').exists(),'Requires Myules party recordings')
    def test_routes(self):
        base=d.parent()
        result=c.verify(c.ROOT,base,d.build(base))
        self.assertEqual(result['routing'],229379)
        cases=result['cases']
        self.assertEqual(len(cases),20)
        self.assertEqual(sum(v['pictures']for v in cases.values()),51)
        self.assertEqual(cases['natural']['timing'],[(22926,23326),(22929,23327)])
        self.assertEqual(cases['natural']['ink'],dict(member=685,refusal=209))
        self.assertEqual(cases['wide']['ink']['member'],920)
        self.assertEqual(cases['remove']['party'],1)


class Wider(TestCase):
    @skipUnless((d.rosemary.FINAL/'test.sfc').exists(),'Requires Rosemary')
    def test_window(self):
        from tools import rosemary_pub_pace as q
        images=q.images()
        self.assertEqual(d.r.sha(images['A']),'853437f30c23c05d2b78633feaaf98e58ef05a595d6141f1a4b38082584849b0')
        self.assertEqual(d.r.sha(images['B']),'985f200fcbf44d770c8b7ef1300b1e921bf18826c7e17bd95d1d37cc7d41881e')
        cart=images['B']
        self.assertEqual(cart[0x535640:0x5357f1],images['center'][0x535640:0x5357f1])
        self.assertEqual(cart[0x535360:0x53539c],images['center'][0x535360:0x53539c])
        self.assertEqual(cart[0x53563f],0)
        self.assertEqual([hex(i)for i in range(q.w.START,q.w.END)if cart[i]!=images['A'][i]],
                         ['0x5355ea','0x535621'])
        self.assertEqual(len(q.w.event(images['center'])['marks']),19)
        for pos in (0x535590,0x53563f,0x535390,0x540ab2,0x98b2d,0x3a2c55,0x3b4964):
            changed=bytearray(images['center'])
            changed[pos]^=1
            with self.subTest(pos=hex(pos)),self.assertRaises(ValueError):
                q.w.build(changed)

    @skipUnless((d.ROOT/'larger/B/markers53/sha256.txt').exists(),'Requires larger-window replays')
    def test_longer(self):
        from tools import rosemary_pub_pace as q
        images=q.images()
        report=q.verify_b(q.w.ROOT/'B',images['center'],images['B'])
        self.assertEqual(report['routing'],229379)
        self.assertEqual(len(report['cases']),20)
        self.assertEqual(report['cases']['natural']['changed'],[])
        self.assertEqual(q.verify_movies(),{
            'before':dict(robin=38,minstrel=38,repeat=38),
            'center':dict(robin=38,minstrel=38,repeat=38),
            'A':dict(robin=38,minstrel=37,repeat=39),
            'B':dict(robin=134,minstrel=101,repeat=39)})
