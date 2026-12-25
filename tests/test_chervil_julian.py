from unittest import TestCase,skipUnless
from unittest.mock import patch

from tools import chervil_julian_check as j,latin

q=j.q


class Layout(TestCase):
    def test_narrow(self):
        self.assertEqual(tuple(q.PAGES),(50639,50459,50472))
        self.assertEqual(sum(len(pages)for pages in q.PAGES.values()),4)
        for pages in q.PAGES.values():
            for page in pages:
                self.assertLessEqual(len(page),3)
                for text in page:
                    self.assertLessEqual(q.a.batch.width(text.replace('Khalid','WWWWWWWW')),128)
        for mode in j.MODES:
            self.assertEqual(j.taps(mode,False),[79615]+j.taps(mode,True))

    def test_gaps(self):
        for text,word in [('Princess Guard','Guard'),('protecting Lady Monika.','Monika'),('You keep Monika safe.','Monika'),
                          ('You keep Monika safe.','safe.')]:
            left=q.a.batch.width(text.partition(word)[0]+'W')-q.a.batch.width('W')
            ink={x for x,_ in latin.compose(text,q.a.batch.FONT)[0]}
            self.assertEqual(min(x for x in ink if x>=left)-max(x for x in ink if x<left)-1,5)
        for name in j.e.EDITS:
            dot=q.a.batch.width(name)
            ink={x for x,_ in latin.compose(name+'.',q.a.batch.FONT)[0]}
            self.assertEqual(min(x for x in ink if x>=dot)-max(x for x in ink if x<dot)-1,1)


@skipUnless((q.c.ROOT/'safe.sfc').exists(),'Requires the private Chervil scene study')
class Pub(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=q.c.build(q.c.c.read())
        cls.trial=q.build(cls.base)

    def test_sources(self):
        self.assertEqual(q.r.sha(self.base),j.e.SHA)
        q.source(self.base)
        with patch.dict(q.PAGES,{50472:(("Goodbye, Khalid.",),)}),self.assertRaisesRegex(ValueError,'English'):
            q.source(self.base)
        stock=q.r.rom_bytes()
        hits=[(n,i)for n,_,lo,hi in q.c.sfc.event_ranges(stock)
              for i in range(lo,hi-1)if stock[i:i+2]==q.h('0491')]
        self.assertEqual(hits,[(0x489,0x3b3129),(0x48a,0x3b3196),(0x48c,0x3b3228),(0x48d,0x3b326c),(0xb15,0x3cc19d)])
        self.assertEqual(stock[0x3cc19b:0x3cc19d],q.h('4800'))

    def test_relocation(self):
        self.assertEqual(q.r.sha(self.trial),j.SHA)
        info=q.event(self.base)
        self.assertEqual(info['events'],{0x491:(0x53a6c0,0x53a710),0x48c:(0x53a71a,0x53a7b0)})
        self.assertEqual(info['waits'],[0x53a70f,0x53a744,0x53a75e,0x53a79d])
        self.assertEqual(len(info['marks']),39)
        self.assertEqual(list(info['calls'].values()),['Princess Guard','Monika','Monika','Khalid'])
        self.assertEqual([p for p in range(q.START,q.STOP)if self.trial[q.MASK+(p-q.START)//8]&1<<(p%8)],info['marks'])
        self.assertEqual(self.trial[0x53a71a:0x53a71d],q.h('049128'))
        self.assertEqual(self.trial[0x53a79e:0x53a7b0],self.base[0x3b325a:0x3b326c])
        self.assertEqual(self.trial[0x53a2c8:q.START],self.base[0x53a2c8:q.START])
        self.assertEqual(q.r.sha(q.build(q.c.build(q.c.c.read(),clear=False))),
                         'e57b211f7bc06eca40c136e8cbbac9695fafaa852ce4e807633859f5f180bcb7')

    def test_guard(self):
        for pos in (q.START,q.STOP-1,q.START-0x400000,q.CODE,q.END-1,q.CODE-0x400000,
                    q.MASK,0x5d127f,q.BOUND,0x5dc005,0x5dc00f,0x5dca40,0x6aa9b2,
                    0x67a380,0x67cba0,0x5d60e5,0x3b3228,0x3b3129,0x3b33ae,q.c.c.show.slot(0x491)):
            data=bytearray(self.base)
            data[pos]^=1
            with self.subTest(at=hex(pos)),self.assertRaises(ValueError):
                q.guard(data)
        data=bytearray(self.base)
        data[0x680123:0x680127]=q.h('5c30256a')
        with self.assertRaisesRegex(ValueError,'Long reference'):
            q.guard(data)

    @skipUnless((j.ROOT/'results.json').exists(),'Requires the paired Julian replays')
    def test_replay(self):
        report=j.verify(j.ROOT,self.base,self.trial)
        self.assertEqual(report['routing'],229379)
        self.assertEqual(sum(row['exact']for row in report['cpu'].values()),9235)
        self.assertEqual(sum(row['new']for row in report['cpu'].values()),5)
        cases=report['cases']
        self.assertEqual([cases[m]['end']for m in ('walk','slow')],[80293,80668])
        self.assertEqual(sum(v['windows']for v in cases.values()),66)
        self.assertEqual(sum(v['pictures']for v in cases.values()),152)
