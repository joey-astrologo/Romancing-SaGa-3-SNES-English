from unittest import TestCase, skipUnless
from tools import fennel_route as f

STUDY=f.ROOT/f.STUDY[:8]


class Route(TestCase):
    def test_normalized_inputs(self):
        for h,hashval in zip(f.HEROES,(
                '07c23c1cf2a892d1a5b4240f0e69336578e7ae04bd48e0c5be9361ebb796d510',
                '4122f0699e648f33b48f41fa620ff3a84aca7bb5c5e2830da9da700c529cd2ef')):
            t=f.tape(h,f.later(h)[-1])
            self.assertEqual(f.r.sha(t),hashval)
            delta=f.OFFSETS[h]
            self.assertEqual(f.tape(h,4300,[(4104,4111,255),(4106,4110,8)])[4104+delta:4111+delta],
                             bytes([255,255,8,8,8,8,255]))
            with self.assertRaisesRegex(ValueError,'override'):
                f.tape(h,4200,[(4180,4201,8)])
            self.assertEqual(len(f.translated(h)),16 if delta else 24)
            self.assertEqual(f.photos(h),f.STAMPS[:12]if delta else f.STAMPS)
        self.assertEqual(len(set(f.LINES)),16)

    def test_pressure(self):
        for h in f.HEROES:
            delta=f.OFFSETS[h]
            tr=f.tape(h,8000,f.inputs(h))[delta:]
            t=5687 if h=='katarina'else 5686
            self.assertEqual(tr[t-1:t+5],bytes([255,8,8,8,8,255]))
            self.assertEqual(tr[6419:6423],bytes([8]*4))
            self.assertEqual(tr[7679:7683],bytes([8]*4))
            self.assertIn(t-1,f.translated(h))

    @skipUnless((f.ROOT/'gate/katarina/field.tsv').exists(),'Requires the original bedroom tapes')
    def test_controls(self):
        result=f.verify()
        self.assertEqual(result['gate'],17)
        for h,n,names,stops,exit_tick in (('monika',9,11,11,6434),('katarina',16,14,17,7659)):
            row=result[h]
            self.assertEqual((len(row['labels']),len(row['calls']),len(row['waits']),row['exit']),
                             (n,names,stops,exit_tick))
            report=f.compare(f.CONTROL,h)
            self.assertEqual((report['delta'],report['first'],report['post'],report['path']),(0,{}, {},True))

    @skipUnless((f.CONTROL/'monika/schedule.json').exists(),'Requires the Monika control')
    def test_reject_wrong_branch(self):
        rows=f.read(f.CONTROL,'monika')
        rows[6434][1]='842'
        with self.assertRaisesRegex(ValueError,'branch'):
            f.baseline(rows,'monika',f.dill.read(),{})

    @skipUnless((STUDY/'same/monika/field.tsv').exists(),'Requires ten translated bedroom recordings')
    def test_trial(self):
        from tools import fennel_palace as p
        result=f.verify_trial(STUDY,(STUDY/'test.sfc').read_bytes(),p.event(f.dill.read()),p.PAGES)
        self.assertEqual(result['sha256'],f.STUDY)
        self.assertEqual(result['markers'],328)
        cases=result['cases']
        self.assertEqual(len(cases),10)
        self.assertEqual([sum(x[k]for x in cases.values()) for k in ('lines','live','gaps')],[425,90,75])
        self.assertEqual(cases['normal/katarina']['last'],'496')
        self.assertEqual(cases['normal/monika']['last'],'B3E')
        self.assertEqual(cases['same/katarina']['marks'],318)
        with self.assertRaisesRegex(ValueError,'ink mismatch'):
            f.ink(STUDY/'I/katarina','katarina','Li',p.PAGES)

    @skipUnless((STUDY/'isolate/monika/field.tsv').exists(),'Requires initial Monika trial')
    def test_untuned_camera_step(self):
        first=f.compare(STUDY/'isolate','monika')
        self.assertEqual(first['delta'],0)
        self.assertEqual(first['post']['x'][0],9653)
        self.assertEqual(first['post']['rng'],(15835,15835,'96','128'))
        self.assertEqual(first['post']['party'][0],27250)
        self.assertFalse(first['path'])
        tuned=f.compare(STUDY/'normal','monika')
        self.assertEqual(set(tuned['post']),{'wram'})
        self.assertTrue(tuned['path'])

    @skipUnless((f.r.WORK/'fennel/fixed/bedroom/WWWWWWWW/monika/field.tsv').exists(),
                'Requires Fennel combined recordings')
    def test_combined(self):
        from tools import fennel_palace as p
        folder=f.r.WORK/'fennel/fixed'
        proof=f.verify_trial(folder/'bedroom',(folder/'test.sfc').read_bytes(),p.event(f.dill.read()),p.PAGES)
        self.assertEqual(proof['sha256'],'e7474956ecb4d4b57fc16c3175906c1c7c62510bf5c813fc500f00d174563317')
        cases=proof['cases']
        self.assertEqual(sum(case['visible'] for case in cases.values()),780)
        self.assertEqual(cases['normal/katarina']['fire'],[22,15])
        self.assertEqual(cases['normal/monika']['motion'],92)
        self.assertEqual(cases['normal/katarina']['motion'],102)
        self.assertEqual(proof['markers'],328)
