from unittest import TestCase,skipUnless
from unittest.mock import patch

from tools import chervil_scene_check as t
from tools import latin

q=t.q


class Windows(TestCase):
    def test_pages(self):
        self.assertEqual(tuple(q.PAGES),(49868,49875,49885,49890,49910,49920,49937,49943))
        self.assertEqual(sum(len(v)for v in q.PAGES.values()),14)
        for n,pages in q.PAGES.items():
            wide=n in (49875,49890,49920,49943)
            for page in pages:
                self.assertLessEqual(len(page),4 if wide else 3)
                for text in page:
                    self.assertLessEqual(q.a.batch.width(text.replace('Khalid','WWWWWWWW')),208 if wide else 128)
        self.assertEqual(t.taps(True)[-1],t.taps(False)[-1])
        self.assertEqual(t.taps(True,True)[-1]-t.taps(False,True)[-1],120)

    def test_gaps(self):
        for word in ('Pidona','Ellen','Monika'):
            text,=[s for pages in q.PAGES.values()for p in pages for s in p if word in s]
            left=q.a.batch.width(text.partition(word)[0]+'W')-q.a.batch.width('W')
            ink={x for x,_ in latin.compose(text,q.a.batch.FONT)[0]}
            self.assertEqual(min(x for x in ink if x>=left)-max(x for x in ink if x<left)-1,5)
        for name in t.EDITS:
            dot=q.a.batch.width(name)
            ink={x for x,_ in latin.compose(name+'.',q.a.batch.FONT)[0]}
            self.assertEqual(min(x for x in ink if x>=dot)-max(x for x in ink if x<dot)-1,1)


@skipUnless((q.c.FINAL/'test.sfc').exists(),'Requires the Chervil cartridge')
class Scene(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=q.c.read()
        cls.trial=q.build(cls.base)

    def test_original(self):
        src=q.source(self.base)
        self.assertEqual((src[49868][0],src[49943][1]),(0x3b2c05,0x3b2d3e))
        with patch.dict(q.PAGES,{49937:(('South.',),)}),self.assertRaisesRegex(ValueError,'English'):
            q.source(self.base)
        stock=q.r.rom_bytes()
        # Two 04 81 patterns in 041 follow 48 00. The one in 73B follows 35.
        hits=[(n,i)for n,_,lo,hi in q.sfc.event_ranges(stock)
              for i in range(lo,hi-1)if stock[i:i+2]==q.h('0481')]
        self.assertEqual(hits,[(0x41,0x3a17aa),(0x41,0x3a17b3),(0x477,0x3b2915),(0x73b,0x3bf53c)])
        self.assertEqual([stock[i-2:i] for _,i in hits[:2]],[q.h('4800')]*2)
        self.assertEqual(stock[0x3bf53b],0x35)
        self.assertEqual(stock[0x3b2912:0x3b2917],q.h('3334cc0481'))

    def test_layout(self):
        self.assertEqual(q.r.sha(self.trial),t.SHA)
        info=q.event(self.base)
        self.assertEqual(info['events'],{0x481:(0x53a2c8,0x53a6b9)})
        self.assertEqual(len(info['marks']),194)
        self.assertEqual(list(info['calls'].values()),list(q.TOKENS))
        self.assertEqual(len(info['actors']),1)
        self.assertEqual([pc for pc in range(q.START,q.STOP)if
                          self.trial[q.MASK+(pc-q.START)//8] & 1<<(pc%8)],info['marks'])
        self.assertEqual(self.trial[q.START:q.START+29],self.base[0x3b2be8:0x3b2c05])
        self.assertEqual(self.trial[0x53a6a9:0x53a6b9],self.base[0x3b2d3e:0x3b2d4e])
        self.assertEqual(self.trial[0x67e080:0x67e100],self.base[0x67e080:0x67e100])
        self.assertEqual(self.trial[0x6744c0:0x674500],self.base[0x6744c0:0x674500])
        self.assertEqual(self.trial[0x5d1040:0x5d11d9],self.base[0x5d1040:0x5d11d9])
        self.assertEqual(q.r.sha(q.build(self.base,clear=False)),
                         '7e0d4dc2ebba9123ecde49ee9e69f7ddc14c742ff9f6b5285a3e70460e3aee2c')

    def test_guard(self):
        for addr in (q.START,q.START-0x400000,q.SLOT,q.MASK,q.BOUND,q.CODE,q.END-1,
                     0x3b2915,0x3b2d03,0x5d60c7,0x5d60e5,0x5d7ae0,0x67cb27,0x67cbaa,0x67e080):
            data=bytearray(self.base)
            data[addr]^=1
            with self.subTest(location=hex(addr)),self.assertRaises(ValueError):
                q.guard(data)
        data=bytearray(self.base)
        data[0x684000:0x684004]=q.h('5c e5 60 5d')
        with self.assertRaisesRegex(ValueError,'branch gap'):
            q.guard(data)

    @skipUnless((q.ROOT/'period-probe/name.png').exists(),'Requires the period negative control')
    def test_period(self):
        from PIL import Image
        d=q.ROOT/'period-probe'
        unpunctuated=q.build(self.base,period=False)
        self.assertEqual((d/'sha256.txt').read_text(),q.r.sha(unpunctuated))
        with self.assertRaisesRegex(ValueError,'Different ink'):
            t.ink(d,'I')
        with Image.open(d/'name.png')as a,Image.open(t.ROOT/'trial/I/name.png')as b:
            delta={(i%256,i//256)for i,(x,y)in enumerate(zip(a.convert('RGB').getdata(),b.convert('RGB').getdata()))if x!=y}
        self.assertTrue(delta)
        self.assertTrue(all(18<=x<=25 and 39<=y<=54 for x,y in delta))

    @skipUnless((t.ROOT/'results.json').exists(),'Requires the Ellen controller recordings')
    def test_recordings(self):
        result=t.verify(t.ROOT,self.base,self.trial,continuation=t.ROOT)
        self.assertEqual(result['cpu'],dict(identical=6156,new=7,rejected=38))
        self.assertEqual(result['routing'],229379)
        cases=result['cases']
        self.assertEqual(cases['walk']['frames'],[7928,7928])
        self.assertEqual(sum(v['pictures']for v in cases.values()),112)
        self.assertEqual(sum(v['windows']for v in cases.values()),82)
