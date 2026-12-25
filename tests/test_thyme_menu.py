"""Both sign placements on the same compact signed Equipment columns."""
import unittest
from tools import thyme_menu as t


class Deltas(unittest.TestCase):
    def test_native_and_fixture_distinct(self):
        self.assertEqual(t.deltas('normal',False),(6,1))
        self.assertEqual(t.deltas('normal',True),(-3,-3))
        self.assertEqual(t.deltas('mixed',False),(10,-10))
        self.assertEqual(t.deltas('mixed',True),(-15,-25))
        self.assertEqual(t.deltas('neutral',False),(0,-10))
        self.assertEqual(t.deltas('swap',True),(29,21))
        self.assertEqual(t.deltas('limits',True),(-3,-3))
        self.assertEqual(t.deltas('limits',True,display=True),(-99,-10))


ROOT=t.ROOT/'paired'


@unittest.skipUnless((t.basil.FINAL/'test.sfc').exists(),'Local Basil control')
class Images(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.base()
        cls.fixed=t.apply(cls.base)
        cls.closer=t.apply(cls.base,closer=True)

    def test_scope(self):
        self.assertEqual(t.r.sha(self.fixed),t.SHA)
        self.assertEqual(t.r.sha(self.closer),t.CLOSER)
        self.assertEqual(t.edits(self.base),[(pc,bytes.fromhex('22a0d065ea')) for pc in t.CALLS])
        for pc,data in t.edits(self.base,closer=True):
            self.assertTrue(0x568f4<=pc<pc+len(data)<=0x5695e or
                            0x65d000<=pc<pc+len(data)<=0x65dcc0)
            self.assertEqual(data,self.closer[pc:pc+len(data)])
        self.assertEqual(self.closer[0x65d200:0x65d740],t.gear.restore(self.base,True))
        self.assertEqual(self.closer[0x65d780:0x65dcc0],
                         t.gear.ash_digits.atlas(self.base)+t.gear.signs(self.base))
        self.assertEqual(t.sources(self.base)[109],('Byakko Armor',25,15))

    def test_collision_guards(self):
        for offset in (*t.CALLS,0x56933,0x56956,0x5cba8,0x2dba40,0x2dbfc0,0x5e0029,
                       0x65d19b,0x65d6c0,0x65d780,0x65d800,0x65dcbf,0x56d92):
            test=bytearray(self.base)
            test[offset]^=1
            with self.subTest(offset=hex(offset)),self.assertRaises(ValueError):
                t.edits(bytes(test),closer=True)
        for cart in (self.fixed,self.closer):
            with self.assertRaises(ValueError):
                t.edits(cart)

    def test_signed_range(self):
        # Build a pair of native rows from the SFC digit and sign masks.
        v=bytearray(65536)
        v[0x4020:0x42a0]=self.base[0x2dba40:0x2dbcc0]
        v[0x4320:0x47e0]=self.base[0x65d800:0x65dcc0]
        v[0x47e0:0x4860]=t.gear.restore(self.base,True)[-128:]
        v[0x7840:0x78c0]=self.base[0x2dbfc0:0x2dc040]
        for n in range(100):
            for value,p in [(n,0xad94),(-n,0xae14)]:
                palette=0x2800 if value<0 else 0x2400
                signs=[0x388 if value<0 else 0x384]
                for i,tile in enumerate(signs+[2+4*int(x) for x in str(n)]):
                    for side in (0,2):
                        address=p+2*i+32*side
                        v[address:address+2]=(palette+tile+side).to_bytes(2,'little')
            for closer in (False,True):
                data,masks=t.video(bytes(v),self.base,(n,-n),closer=closer)
                sign=masks[0][1]
                digits=set.union(*(row[1]for row in masks[1:1+len(str(n))]))
                expected={(178+(6 if n>=10 else 0)+10*i+x,350+2*y+h)
                          for i,number in enumerate(str(n))
                          for x,y in t.gear.ash_digits.digits.glyph(self.base,int(number))
                          for h in (0,1)}
                self.assertEqual(expected,digits)
                self.assertGreaterEqual(min(x for x,y in digits)-max(x for x,y in sign)-1,2)
                self.assertEqual(len(data),65536)

    @unittest.skipUnless((ROOT/'checks-B.json').exists(),'Local signed Equipment recordings')
    def test_paired_mesen(self):
        for closer,image in [(False,self.fixed),(True,self.closer)]:
            results=t.verify(ROOT,self.base,image,closer=closer)
            for k,n in dict(states=11347,events=22388,calls=18,reads=12,video=1231,party=462).items():
                self.assertEqual(sum(m[k]for m in results.values()),n)
            self.assertEqual(sum(len(m['poses'])for m in results.values()),104)
            self.assertEqual(results['shoulder']['blank_end_lines'],[253]*9+[240+closer])
            self.assertEqual(max(x['peak_draw_clocks'] for x in results.values()),3364)


COMBINED=t.r.WORK/'thyme/trial'


@unittest.skipUnless((COMBINED/'equipment/checks.json').exists(),'Combined Thyme recordings')
class CombinedMenus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=(COMBINED/'no_menu.sfc').read_bytes()
        cls.image=(COMBINED/'test.sfc').read_bytes()

    def test_combined_equipment(self):
        self.assertEqual(t.r.sha(self.base),'4b3cba1f65e388605c5ee8c9be7b7fb5a9fc9880ffe70fcf80d7eb2261b6158b')
        self.assertEqual(t.r.sha(self.image),'403d830cbf73b759334cdc7f696316fbf5ad5436ed015463e89898baccd23586')
        folder=COMBINED/'equipment'
        results=t.verify(folder,self.base,self.image)
        self.assertEqual(sum(m['video'] for m in results.values()),1231)
        self.assertEqual(sum(m['party'] for m in results.values()),462)
        self.assertEqual(sum(m['states'] for m in results.values()),11347)
        self.assertEqual(sum(report['states'] for m in results.values() for report in m['phase'].values()),39)
        self.assertIn(8880,results['normal']['phase'][8880]['matched_control'])
        self.assertEqual(results['neutral']['phase'][8640]['matched_control'],8640)
        self.assertEqual(results['limits']['phase'][8640]['matched_control'],8637)
        for mode in (*t.MODES,*t.EXTRA):
            for side in ('control','trial'):
                for key in ('trace.tsv','beam.tsv'):
                    with self.subTest(mode=mode,side=side,key=key):
                        self.assertEqual(t.r.sha((folder/mode/side/key).read_bytes()),
                                         t.r.sha((ROOT/mode/side/key).read_bytes()))

    @unittest.skipUnless((COMBINED/'formation/other/trial/sha256.txt').exists(),'Combined Formation evidence')
    def test_combined_formation(self):
        from tools import sequoia_formations as f
        folder=COMBINED/'formation'
        digest=t.r.sha(self.image)
        with self.assertRaisesRegex(ValueError,'combined Thyme'):
            f.overlap(folder,digest,True,compact_image=self.base,thyme=True)
        with self.assertRaisesRegex(ValueError,'combined Basil'):
            f.overlap(folder,digest,True,compact_image=self.image,basil=True)
        with self.assertRaisesRegex(ValueError,'Wrong compact Equipment test'):
            f.overlap(folder,digest,True,compact_image=self.image)
        result=f.verify(folder,self.image,compact=True,thyme=True)
        self.assertTrue(result['corrected'])
        self.assertEqual(sum(case['states'] for case in result['formations'].values()),22888)
        self.assertEqual(result['formations']['n6']['choices'],list(range(11)))
        self.assertEqual(result['skills']['equipment']['dma'],787)
        self.assertEqual(result['skills']['direct']['dma'],1175)


ALIGNED=t.r.WORK/'thyme/aligned'


@unittest.skipUnless((ALIGNED/'equipment/checks.json').exists(),'Aligned Thyme recordings')
class AlignedMenus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from tools import thyme
        cls.base=(ALIGNED/'no_menu.sfc').read_bytes()
        cls.image=thyme.read(ALIGNED)

    def test_aligned_equipment(self):
        self.assertEqual(t.r.sha(self.base),'d13aaca7076efe6a062ff4df1dfec09818070ab0760f4797891a4c385afe0fad')
        self.assertEqual(t.r.sha(self.image),'e0aae4a2dfa3778fe54106355993be1b7f7309f137f3603bec54ee16553b3610')
        folder=ALIGNED/'equipment'
        results=t.verify(folder,self.base,self.image)
        self.assertEqual(sum(m['video'] for m in results.values()),1231)
        self.assertEqual(sum(m['party'] for m in results.values()),462)
        self.assertEqual(sum(m['states'] for m in results.values()),11347)
        self.assertEqual(sum(len(m['poses']) for m in results.values()),104)
        self.assertEqual(sum(report['states'] for m in results.values() for report in m['phase'].values()),39)
        for mode,frame in [('normal',8880),('shoulder',8880),('shoulder',9000)]:
            self.assertEqual(results[mode]['phase'][frame]['matching'],list(range(frame-6,frame+7)))
        for mode in (*t.MODES,*t.EXTRA):
            for side in ('control','trial'):
                for key in ('trace.tsv','beam.tsv'):
                    with self.subTest(mode=mode,side=side,key=key):
                        self.assertEqual(t.r.sha((folder/mode/side/key).read_bytes()),
                                         t.r.sha((ROOT/mode/side/key).read_bytes()))

    @unittest.skipUnless((ALIGNED/'formation/other/trial/sha256.txt').exists(),'Aligned Formation evidence')
    def test_aligned_formation(self):
        from tools import sequoia_formations as f
        folder=ALIGNED/'formation'
        digest=t.r.sha(self.image)
        with self.assertRaisesRegex(ValueError,'combined Thyme'):
            f.overlap(folder,digest,True,compact_image=self.base,thyme=True)
        with self.assertRaisesRegex(ValueError,'combined Thyme'):
            f.overlap(folder,t.r.sha(self.base),True,compact_image=self.base,thyme=True)
        with self.assertRaisesRegex(ValueError,'combined Thyme'):
            f.overlap(folder,digest,True,compact_image=self.image,basil=True,thyme=True)
        result=f.verify(folder,self.image,compact=True,thyme=True)
        self.assertTrue(result['corrected'])
        self.assertEqual(sum(case['states'] for case in result['formations'].values()),22888)
        self.assertEqual(result['formations']['n6']['choices'],list(range(11)))
        self.assertEqual(result['skills']['equipment']['dma'],787)
        self.assertEqual(result['skills']['direct']['dma'],1175)
        self.assertEqual(result['skills']['equipment']['corrected_frames'],(2940,3120,3180))
