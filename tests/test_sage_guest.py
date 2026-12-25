from unittest import TestCase,skipUnless
from tools import sage_guest as g, sage_bedroom as s


class GuestEvidence(TestCase):
    def test_tapes(self):
        self.assertEqual(g.r.sha(g.c.kitchen.tape()[:g.ENTRY]+g.tape('walk')),g.COLD)
        for case in g.CASES:
            tape=g.tape(case)
            self.assertEqual(len(tape)+g.ENTRY,g.frames(case)[-1])
            self.assertEqual(g.frames(case)[-1],80910 if case=='slow' else 80100)
            self.assertEqual(tape[78334+g.shift(case)-g.ENTRY:],g.c.route()[78334-g.ENTRY:])
            self.assertEqual([t for t in range(76552,78334+g.shift(case))if tape[t-g.ENTRY]!=255],
                             [t+i for t in g.taps(case)for i in range(3)])
            self.assertEqual(len(g.shots(case)),10)
            self.assertEqual(g.shots(case)[3],g.taps(case)[2]+143)

    def test_literal_and_edited_names(self):
        words=g.wording('walk',s.PAGES)
        self.assertEqual(words[3],("I-it's me,",'Monika.'))
        self.assertEqual(words[4],('Is something the','matter, Milady?'))
        self.assertEqual(words[9],("You needn't worry.",))
        for case in g.CASES:
            m,j=g.names(case)
            rows=g.wording(case,s.PAGES)
            self.assertEqual(rows[3][1],m+'.')
            self.assertEqual(rows[7][0],'Lady '+m+',')
            self.assertEqual(rows[8][0],j)
            self.assertTrue(all(g.c.a.batch.width(text)<=144 for page in rows for text in page))
        with self.assertRaisesRegex(ValueError,'Steam wording'):
            g.wording('walk',{**s.PAGES,45974:(("It's me,",'Monika.'),)})

    @skipUnless((g.CONTROL/'m-narrow/field.tsv').exists(),'Requires private guest controls')
    def test_controls(self):
        data=g.check_controls()
        self.assertEqual(len(data),11)
        self.assertEqual(data['walk']['handoff'],76521)
        self.assertEqual(data['monika']['handoff'],76520)
        self.assertEqual(data['m-wide']['handoff'],76524)
        self.assertEqual(data['walk']['spans'][3],(77578,77710))
        self.assertEqual(data['slow']['spans'][3],(77848,77980))
        self.assertTrue(all(len(row['live'])==4 for row in data.values()))

    @skipUnless((g.ROOT/'solo/m-short/t78033.png').exists(),'Requires rejected W and Li examples')
    def test_comma_corruption(self):
        self.assertEqual(g.negative(),{'m-short':30,'m-two':33})
        for case in ('m-short','m-two'):
            with self.assertRaisesRegex(ValueError,'Ink mismatch'):
                g.ink(g.ROOT/'solo'/case,case,s.PAGES)

    @skipUnless((g.ROOT/'fixed/m-narrow/field.tsv').exists(),'Requires standalone guest recordings')
    def test_corrected(self):
        base=s.t.read(s.t.ALIGNED)
        trial=s.build(base,timed=False)
        self.assertEqual(g.r.sha(trial),'0df2ebda858e9aae2636b7aa18b4200da08a73e091590133c447ed83bfbb5e28')
        info=s.event(base,timed=False)
        root=g.ROOT/'fixed'
        result=g.verify(root,trial,info)
        self.assertEqual(len(result['cases']),11)
        for case,data in result['cases'].items():
            self.assertEqual(data['gap'],5)
            self.assertEqual(data['spans'][3][1]-data['spans'][3][0],132)
            self.assertEqual(len(data['live']),4 if case in ('m-narrow','m-short','m-two')else 3)
        altered={**info,'actors':[v+1 for v in info['actors']]}
        with self.assertRaisesRegex(ValueError,'Wrong depth-two name'):
            g.read(root,'m-narrow',result['sha256'],altered)
        with self.assertRaisesRegex(ValueError,'Missing bedroom page'):
            g.read(root,'walk',result['sha256'],{**info,'waits':list(reversed(info['waits']))})

    def test_punctuation_selector(self):
        base=s.t.read(s.t.ALIGNED)
        old,new=s.build(base,timed=False),s.build(base)
        self.assertEqual(g.r.sha(new),'f1bfba9f5ea9ec6eea6c03ae2e5c6bf6dd38250c518d092564498a565f4a0f52')
        self.assertEqual(new[0x542308:0x54230a],bytes.fromhex('d076'))
        self.assertEqual(new[0x542356:0x54235a],bytes(4))
        code=new[0x542380:0x54239f]
        for target in ('5cca87ef','ea5c1ca3c6','5c00cb5d'):
            self.assertIn(bytes.fromhex(target),code)
        self.assertEqual(new[s.START:s.END],old[s.START:s.END])
        self.assertEqual(new[0x5dca40:0x5dd000],old[0x5dca40:0x5dd000])

    @skipUnless((g.r.WORK/'sage/combined/guest/m-narrow/field.tsv').exists(),'Requires earlier guest recordings')
    def test_before_retiming(self):
        from tools import sage
        info=s.event(s.t.read(s.t.ALIGNED),timed=False)
        result=g.verify(sage.FIRST/'guest',(sage.FIRST/'test.sfc').read_bytes(),info)
        self.assertEqual(result['sha256'],sage.REJECTED)

    @skipUnless((g.r.WORK/'sage/timed/guest/m-narrow/field.tsv').exists(),'Requires combined guest recordings')
    def test_retimed(self):
        from tools import sage
        info=s.event(s.t.read(s.t.ALIGNED))
        result=g.verify(sage.TIMED/'guest',(sage.TIMED/'test.sfc').read_bytes(),info)
        self.assertEqual((result['sha256'],result['controller']),(sage.PREVIOUS,80100))
        self.assertEqual(set(result['cases']),set(g.CASES))
        self.assertEqual(result['cases']['walk']['maps'][-1],(79277,'220'))
        self.assertEqual(result['cases']['slow']['maps'][-1],(80087,'220'))
        self.assertEqual(result['cases']['walk']['spans'][3],(77576,77708))

    @skipUnless(all((g.r.WORK/f'sage/{k}/guest/m-narrow/field.tsv').exists()for k in ('combined','timed')),
                'Requires both timing studies')
    def test_retiming_traces(self):
        from tools import sage
        self.assertEqual(g.compare_retiming(sage.FIRST/'guest',sage.TIMED/'guest'),
                         {'walk':0,'slow':0,'monika':0,'sarah':1143,'m-short':1215,'m-wide':1229,
                          'm-two':1181,'m-three':838,'j-short':846,'j-wide':1117,'m-narrow':1388})


    def test_aligned_selector(self):
        base=s.t.read(s.t.ALIGNED)
        timed=s.build(base)
        aligned=s.aligned(base)
        self.assertEqual(g.r.sha(aligned),'374e849f1712166136662d1bceafd88ddf3b5b24e6a80c43ecb778b57588b59c')
        self.assertEqual(aligned[s.START:s.END],timed[s.START:s.END])
        self.assertEqual(aligned[0x5dc03e:0x5dc042],base[0x5dc03e:0x5dc042])
        self.assertEqual(aligned[0x5dc012:0x5dc01c],bytes.fromhex('ad1bd5c9dd04f0f0ebea'))
        self.assertEqual(aligned[0x5dc01c:0x5dc042],base[0x5dc01c:0x5dc042])
        self.assertEqual(aligned[0x5dca40:0x5dd000],timed[0x5dca40:0x5dd000])

    @skipUnless((g.r.WORK/'sage/aligned/guest/m-narrow/field.tsv').exists(),'Requires aligned guest recordings')
    def test_combined(self):
        from tools import sage
        info=s.event(s.t.read(s.t.ALIGNED))
        result=g.verify(sage.FINAL/'guest',sage.read(),info)
        self.assertEqual((result['sha256'],result['controller']),(sage.SHA,80100))
        self.assertEqual(set(result['cases']),set(g.CASES))
        self.assertEqual(result['cases']['walk']['spans'][3],(77576,77708))

    @skipUnless(all((g.r.WORK/f'sage/{k}/guest/m-narrow/field.tsv').exists()for k in ('timed','aligned')),
                'Requires both depth selector recordings')
    def test_alignment_traces(self):
        from tools import sage
        self.assertEqual(g.compare_alignment(sage.TIMED/'guest',sage.FINAL/'guest'),
                         {'walk':816,'slow':1983,'monika':1599,'sarah':419,'m-short':1134,'m-wide':963,
                          'm-two':1272,'m-three':736,'j-short':1662,'j-wide':1614,'m-narrow':1294})
