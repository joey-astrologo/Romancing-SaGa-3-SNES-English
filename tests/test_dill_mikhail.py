from unittest import TestCase, skipUnless

from tools import dill_mikhail as m


def altered(data,at):
    return data[:at]+bytes((data[at]^1,))+data[at+1:]


class Storm(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=m.s.read()
        cls.info=m.event(cls.base,both=True)
        cls.full=m.build(cls.base,both=True)

    def test_exact_words_and_pauses(self):
        source=m.source.source(self.base)
        m.wording(source)
        for key,lines in ((59020,(sum(m.PAGES[59020],()),)),(59011,(('Yes, milord!',),))):
            with self.assertRaisesRegex(ValueError,'Steam text'):
                m.wording(source,{**m.PAGES,key:lines})
        self.assertEqual(len(set(m.LABELS)),8)
        self.assertEqual(max(m.a.batch.width(t)for page in m.views()for t in page),200)

    def test_layout(self):
        self.assertEqual(m.r.sha(self.full),m.FULL)
        self.assertEqual(self.info['events'],{0x844:(0x539360,0x53975b),0x845:(0x53975c,0x539860)})
        self.assertEqual(len(set(self.info['marks'])),177)
        self.assertEqual([self.full[p]for p in self.info['waits']],[0x2c]*10)
        self.assertEqual([self.full[p-2:p].hex()for p in self.info['names']],['4a05','3b08','4a06','4a06'])
        self.assertEqual(self.full[0x67443b:0x67443f].hex(),'5c2a2154')
        self.assertEqual(self.full[0x6744e1:0x6744e5].hex(),'5cc087ef')
        m.protocol_bytes(self.full,self.info)
        with self.assertRaisesRegex(ValueError,'markers'):
            m.protocol_bytes(altered(self.full,m.layout.MASK+(m.START-m.layout.START)//8),self.info)
        with self.assertRaisesRegex(ValueError,'reader'):
            m.protocol_bytes(altered(self.full,0x674400),self.info)

    def test_original_guard_report_control(self):
        info=m.event(self.base)
        guard=m.build(self.base)
        self.assertEqual(m.r.sha(guard),m.GUARD)
        self.assertEqual(info['events'],{0x845:(0x539360,0x539464)})
        self.assertEqual(len(info['marks']),19)
        m.protocol_bytes(guard,info)
        p=m.c.g.f.TABLE+5*0x844
        self.assertEqual(guard[p:p+5],bytes(5))
        lo,hi=info['events'][0x845]
        dest,end=self.info['events'][0x845]
        self.assertEqual(guard[lo:hi],self.full[dest:end])

    def test_reject_foreign_edits(self):
        for addr in (m.START,0x6744ff,0x3c118c,m.c.g.f.TABLE+5*0x845,0x5d7ab1,0x5d7af5):
            with self.subTest(addr=hex(addr)),self.assertRaisesRegex(ValueError,'storm'):
                m.event(altered(self.base,addr),both=True)

    def test_button_timing(self):
        self.assertEqual(len(m.SLOW),10)
        self.assertTrue(all(m.suppress(t,1) and not m.suppress(t+120,1)for t in m.SLOW))
        self.assertTrue(all(m.suppress(3118,n) and not m.suppress(3119,n) for n in (2,3)))
        self.assertEqual(m.shots(True)[-22:],tuple(t+330 for t in m.LATE))

    @skipUnless((m.ROOT/'full/long/field.tsv').exists(),'Requires private Mikhail controls')
    def test_recordings(self):
        root=m.ROOT/'full'
        result=m.verify(root,self.full)
        self.assertEqual((result['records'],result['lines'],result['calls']),(8,100,18))
        self.assertEqual((result['cursor_diffs'],result['clock_ticks'],result['late_matches']),(28,329,22))
        self.assertEqual(result['paths'],344)
        self.assertEqual(result['final'],'B3B')
        self.assertEqual(result['normal'][6],(2263,2280))
        self.assertEqual(result['slow'][6],(2983,3150))
        data=m.read(root/'walk',m.FULL,m.shots(True))
        data[1029][10]='000000'
        with self.assertRaisesRegex(ValueError,'live storm call'):
            m.live(data,self.info)
        with self.assertRaisesRegex(ValueError,'ink mismatch'):
            m.ink(root/'wide',(1200,),name='Luna')

    @skipUnless((m.r.WORK/'dill/wide/mikhail/long/field.tsv').exists(),'Requires combined recordings')
    def test_combined(self):
        root=m.r.WORK/'dill/wide'
        result=m.verify(root/'mikhail',(root/'test.sfc').read_bytes())
        self.assertEqual(result['image'],'5ea789a9e92376b79213853fe7f12565f26415be6812f9b29d508ef3dc729ab3')
        self.assertEqual(result['late_matches'],22)

    @skipUnless((m.r.WORK/'dill/aligned/mikhail/long/field.tsv').exists(),'Requires aligned Dill recordings')
    def test_aligned(self):
        root=m.r.WORK/'dill/aligned'
        play=root/'mikhail'
        result=m.verify(play,(root/'test.sfc').read_bytes())
        self.assertEqual(result['image'],'b617e79188f75248a37869d1c00f36dce4f2fa5a68955dd31717ffaa24585743')
        self.assertEqual(m.r.sha((play/'walk/field.tsv').read_bytes()),
                         '0a3d64ca187f12a9a8514e2dbf591fd752f011075c0328e2c84c4f21e106582a')
        self.assertEqual(result['late_matches'],22)
        self.assertEqual(result['calls'],18)
        self.assertEqual(result['lines'],100)

    @skipUnless((m.r.WORK/'dill/aligned/extra/mikhail/opening.tsv').exists()and
                (m.r.WORK/'dill/aligned/mikhail/walk/field.tsv').exists(),'Requires both Mikhail controllers')
    def test_tracker_agrees(self):
        root=m.r.WORK/'dill/aligned'
        play=root/'mikhail/walk'
        tracker=root/'extra/mikhail'
        self.assertEqual((tracker/'sha256.txt').read_text().strip(),(play/'sha256.txt').read_text().strip())
        rows=(play/'field.tsv').read_text().splitlines()[50:]
        self.assertEqual([line.split()[:5]for line in rows],
                         [line.split()for line in (tracker/'opening.tsv').read_text().splitlines()])
        for t,label in m.story_map.camp_elm.shots('mikhail',False,True).items():
            self.assertEqual((play/f't{t+330}.png').read_bytes(),(tracker/f'{label}.png').read_bytes())
