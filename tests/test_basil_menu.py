"""F03 ten-pixel figures and restoration of other commands."""
import unittest
from tools import basil, basil_menu as m


@unittest.skipUnless((m.q.TIMED/'A/test.sfc').exists(),'Private Saffron A cartridge')
class Numbering(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.control=m.base()
        cls.image=m.apply(cls.control)

    def test_scope(self):
        self.assertEqual(m.r.sha(self.image),m.SHA)
        self.assertEqual([(hex(p),len(v))for p,v in m.edits(self.control)],
                         [('0x57abe',4),('0x57b27',4),('0x57c49',5),('0x65e300',173),
                          ('0x65e600',896),('0x65ec00',896)])
        for a,b in [(0x57b41,0x57c49),(0x57c4e,0x57cbc),(0x5cba8,0x5cc4e),
                    (0x3d4c40,0x3d4fe8),(0x3dfbea,0x3dfdc1)]:
            self.assertEqual(self.image[a:b],self.control[a:b])

    def test_no_overlap(self):
        for p in (0x57c40,0x57abe,0x3dfd46,0x3d4c40,0x5cba8,0x65e300,0x65e97f,0x65ef7f):
            with self.subTest(at=hex(p)),self.assertRaises(ValueError):
                bad=bytearray(self.control)
                bad[p]^=1
                m.edits(bytes(bad))
        with self.assertRaisesRegex(ValueError,'reference'):
            m.edits(bytes.fromhex('5c00ec65')+self.control[4:])
        with self.assertRaises(ValueError):
            m.apply(self.image)

    def test_decimal_masks(self):
        digits=m.tiles(self.control)
        for number in range(1,42):
            buf=bytearray(65536)
            buf[0x4320:0x46a0]=digits[1]
            for j,n in enumerate(divmod(number,10)):
                tile=2+n*4 if n or j else 0
                for line in (0,1):
                    a=0xa306+2*j+64*line
                    buf[a:a+2]=bytes([tile+line*2 if tile else 0,32])
            expected=m.video(bytes(buf),digits,[number])
            mask=set()
            for x in (3,4):
                ref=expected[0xa300+2*x]
                if ref:
                    mask.update(m.gear._mask(expected,x,12,ref))
            points=set()
            for place,n in enumerate(str(number)[::-1]):
                ink=m.gear.ash_digits.digits.glyph(self.control,int(n))
                points.update((66-10*place+x,190+2*y+i)for x,y in ink for i in (0,1))
            self.assertEqual(mask,points)
        for invalid in [0,42]:
            with self.assertRaisesRegex(ValueError,'Invalid'):
                m.video(bytes(buf),digits,[invalid])

    @unittest.skipUnless((m.ROOT/'checks.json').exists(),'Local Mesen recordings')
    def test_recordings(self):
        outcome=m.verify(m.ROOT,self.control,self.image)
        self.assertEqual(outcome['totals'],dict(states=12046,rows=240,video=350,party=172,
                                                 beam=17896,screens=61))
        self.assertIn(9300,outcome['cases']['back']['screens'])
        self.assertEqual(outcome['cases']['after']['screens'],[2700,2760,2820,3000,3060])
        for mode in m.MODES:
            f=9483 if mode in ('many','back') else 8823
            a,b=[(m.ROOT/k/mode/f'{f}.ppu').read_bytes()for k in ('control','trial')]
            self.assertEqual(len(a),66592)
            self.assertEqual(a,b)


COMBINED=basil.FINAL


@unittest.skipUnless((COMBINED/'journal/checks.json').exists(),'Combined Basil captures')
class CombinedMenus(unittest.TestCase):
    def test_journal(self):
        from tools import sequoia_formations as f
        control=(COMBINED/'no_menu.sfc').read_bytes()
        image=basil.read(COMBINED)
        checked=m.verify(COMBINED/'journal',control,image)
        self.assertEqual(checked['totals'],dict(states=12046,rows=240,video=350,party=172,
                                                beam=17896,screens=61))
        for mode in (*m.MODES,*m.ADJACENT):
            for side in ('control','trial'):
                original=m.ROOT/side/mode/'trace.tsv'
                if original.exists():
                    with self.subTest(mode=mode,side=side):
                        self.assertEqual(m.r.sha(original.read_bytes()),
                                         m.r.sha((COMBINED/'journal'/side/mode/'trace.tsv').read_bytes()))
                        f.same_files(original.parent,COMBINED/'journal'/side/mode,
                                     {'.ppu','.vram','.bin','.srm','.party'})
        extra=COMBINED/'journal/after-stop/before'
        if extra.exists():
            prior=COMBINED/'journal/trial/before'
            suffix=(b'3360\tbeam\t128 225 878\n3360\tbeam\t15 246 1254\n'
                    b'3361\tstate\t0806 092D 0370 0148 0148 02 01 CC 08 02 25\n')
            self.assertEqual((extra/'trace.tsv').read_bytes(),(prior/'trace.tsv').read_bytes()+suffix)
            f.same_files(prior,extra,{'.vram','.bin','.srm','.party','.txt'})

    @unittest.skipUnless((COMBINED/'formation/other/trial/sha256.txt').exists(),'Combined Formation evidence')
    def test_combined_formation(self):
        from tools import sequoia_formations as f
        image=basil.read(COMBINED)
        folder=COMBINED/'formation'
        with self.assertRaisesRegex(ValueError,'Wrong compact Equipment test'):
            f.overlap(folder,basil.SHA,True,compact_image=image)
        with self.assertRaisesRegex(ValueError,'combined Basil'):
            f.overlap(folder,basil.SHA,True,compact_image=m.base(),basil=True)
        result=f.verify(folder,image,compact=True,basil=True)
        self.assertTrue(result['corrected'])
        self.assertEqual(sum(case['states'] for case in result['formations'].values()),22888)
        self.assertEqual(result['formations']['n6']['choices'],list(range(11)))
        self.assertEqual(result['skills']['equipment']['dma'],787)
        self.assertEqual(result['skills']['direct']['dma'],1175)
