"""Spell vendor guards, transactions and paired graphics."""
import unittest
from tools import dill_menu as m


class Masks(unittest.TestCase):
    def test_school_names_and_warnings(self):
        width=lambda label:m.shop.latin.compose(label,m.shop.batch.FONT)[1]
        self.assertEqual(tuple(map(width,m.SCHOOLS)),(31,38,39,33,28,31))
        intro,tail=m.LABELS[830][1].splitlines()
        self.assertEqual(width(intro),198)
        self.assertEqual([width(tail.replace('{SPELL_KIND}',s)) for s in m.SCHOOLS],
                         [119,126,127,121,116,119])
        self.assertEqual((width(m.HINT),width('Forget'),width('required.')),(91,36,47))
        masks=m.masks(bytes(0x2dc280))
        self.assertEqual(len(masks),0xe41)
        self.assertEqual(masks[-1],0)
        self.assertEqual(masks[0x620:0x7a0],bytes(12*32))
        for i,name in enumerate(m.SCHOOLS):
            a=0x840+256*i
            self.assertEqual(masks[a:a+256],m.shop.cell_data('all '+name+'-based spells.',8,1))

    def test_money_spell_and_school(self):
        p=bytearray(1280)
        p[0x31a:0x31c]=(2100).to_bytes(2,'little')
        p[0x3f:0x47]=bytes([255]*8)
        m._party('poor',1275,p)
        with self.assertRaisesRegex(ValueError,'payment'):
            m._party('buy',1155,p)
        p[0x1d]=5
        p[0x2a]=1
        p[0x3f]=0xab
        p[0x31a:0x31c]=(1800).to_bytes(2,'little')
        m._party('buy',1155,p)
        m._party('change',1275,p)
        m._party('forget',1395,p)
        with self.assertRaisesRegex(ValueError,'payment'):
            m._party('forget',1515,p)
        p[0x3f]=255
        m._party('forget',1515,p)
        p[0x2a]=0
        with self.assertRaisesRegex(ValueError,'payment'):
            m._party('forget',1515,p)


PAIRED=m.ROOT/'paired-full'
EARLIER=m.r.WORK/'dill/wide'
JOINED=m.r.WORK/'dill/aligned'


def metrics(test,summary):
    test.assertEqual(tuple(summary),m.MODES)
    for k,n in dict(states=16931,beam=31024,call=531,panels=64,ppu=218).items():
        test.assertEqual(sum(row[k]for row in summary.values()),n)
    test.assertEqual(sum(len(x['poses'])for x in summary.values()),97)
    test.assertEqual(sum(len(x['uploads'])for x in summary.values()),14)
    test.assertEqual(max(x['peak_clocks']for x in summary.values()),3220)


@unittest.skipUnless((m.sage.FINAL/'test.sfc').exists(),'Local Sage fixture')
class Overlay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.control=m.base()
        cls.image=m.apply(cls.control)

    def test_originals(self):
        self.assertEqual(m.sources(),m.LABELS)
        self.assertEqual(m.r.sha(self.control),'ab79bde180049ab0ec4b70f2520f5a80ca83e8a42b8c61bfcc824d38cf5af3e1')
        self.assertEqual(m.r.sha(self.image),m.SHA)
        for p,b in m.edits(self.control):
            self.assertTrue(0x54b02<=p<p+len(b)<=0x552ff or
                            any(a<=p<p+len(b)<=a+n for a,n in m.REGIONS))
            self.assertEqual(self.image[p:p+len(b)],b)
        self.assertEqual(self.control[0x3e9ca6:0x3e9d46],self.image[0x3e9ca6:0x3e9d46])
        self.assertEqual(self.image[0x658280:0x658288],bytes.fromhex('3e4a56626e6e7a7a'))
        self.assertEqual(self.image[0x658540:0x658560],self.control[0x2dc240:0x2dc280:2])

    def test_reject(self):
        for p in (0x54b02,0x54ea9,0x552ff,0x5d84e,0x3dfc33,0x3dfd06,0x3e9ca6,
                  0x2dc240,0x258200,0x658200,0x658280,0x658300,0x659140):
            modified=bytearray(self.control)
            modified[p]^=1
            with self.subTest(p=p),self.assertRaises(ValueError):
                m.edits(bytes(modified))
        with self.assertRaisesRegex(ValueError,'reference'):
            m.edits(bytes.fromhex('22008265')+self.control[4:])
        with self.assertRaises(ValueError):
            m.edits(self.image)

    @unittest.skipUnless((PAIRED/'checks.json').exists(),'Isolated shop recordings')
    def test_standalone(self):
        metrics(self,m.verify(PAIRED,self.control,self.image))


class Integrated(unittest.TestCase):
    def compare(self,root,before,after):
        control=(root/'no_menu.sfc').read_bytes()
        image=(root/'test.sfc').read_bytes()
        self.assertEqual(m.r.sha(control),before)
        self.assertEqual(m.r.sha(image),after)
        metrics(self,m.verify(root/'vendor',control,image))
        if (PAIRED/'checks.json').exists():
            for mode in m.MODES:
                for side in ('control','trial'):
                    self.assertEqual((PAIRED/mode/side/'trace.tsv').read_bytes(),
                                     (root/'vendor'/mode/side/'trace.tsv').read_bytes())

    @unittest.skipUnless((EARLIER/'vendor/checks.json').exists(),'Earlier Dill shop recordings')
    def test_earlier(self):
        self.compare(EARLIER,'c9d8dbf5cd3c96007db9b2f44971bff30fd8d087e3a577460287ac0b4d0be1d0',
                     '5ea789a9e92376b79213853fe7f12565f26415be6812f9b29d508ef3dc729ab3')

    @unittest.skipUnless((JOINED/'vendor/checks.json').exists(),'Aligned Dill shop recordings')
    def test_dill(self):
        self.compare(JOINED,'870fc5709f9c93e7e4d6376690118174638598e4b81296f3b01bf05466685492',
                     'b617e79188f75248a37869d1c00f36dce4f2fa5a68955dd31717ffaa24585743')


@unittest.skipUnless((EARLIER/'menus/spells/trial/sha256.txt').exists()
                     and (m.sage.FINAL/'menus/spells/trial/sha256.txt').exists(),
                     'Original parent-path collision evidence')
class Fixture(unittest.TestCase):
    def test_overridden_party(self):
        # tests/mesen/larch_levels.lua looks for /wide/ anywhere in the path.
        # Reconstruct the entire 1,280-byte party block, and require the exact
        # two different brightness writes. This checks the rejected capture
        # only. No timing differences are allowed by the release verifier.
        for mode,f in [('skills',13470),('spells',13500),('wide',13500)]:
            with self.subTest(mode=mode):
                a,b=[p/'menus'/mode/'trial' for p in (m.sage.FINAL,EARLIER)]
                old,new=[(p/f'{f}.party').read_bytes()for p in (a,b)]
                expected=bytearray(old)
                for i in range(6):
                    expected[128*i+37:128*i+42]=bytes([0,9,10,50,99])
                expected[22:30]=bytes([231,3,1,99,2,100,255,255])
                expected[42],expected[46]=10,50
                self.assertEqual(bytes(expected),new)
                self.assertEqual(sum(x!=y for x,y in zip(old,new)),0 if mode=='wide'else 37)
                def beam(p):
                    return [(f,y,v)for f,y,_,v in (map(int,row.split())for row in
                            (p/'beam.tsv').read_text().splitlines())]
                original,observed=beam(a),beam(b)
                self.assertEqual(len(original),len(observed))
                changes=[(x,y)for x,y in zip(original,observed)if x!=y]
                self.assertEqual(changes,[] if mode=='wide'else
                                 [((t,250,15),(t,252,15))for t in (f+5,f+543)])

    @unittest.skipUnless((JOINED/'menus/wide/trial/sha256.txt').exists(),'Aligned panel recordings')
    def test_corrected_parent(self):
        for mode in ('skills','spells','wide'):
            with self.subTest(mode=mode):
                a,b=[root/'menus'/mode/'trial' for root in (m.sage.FINAL,JOINED)]
                self.assertEqual((b/'sha256.txt').read_text().strip(),
                                 'b617e79188f75248a37869d1c00f36dce4f2fa5a68955dd31717ffaa24585743')
                for name in ('beam.tsv','states.tsv','trace.tsv','draw.tsv'):
                    self.assertTrue((a/name).read_bytes()==(b/name).read_bytes(),name)
                def memory(path):
                    return {f.name for f in path.iterdir()if f.suffix in ('.vram','.oam','.party')}
                files=memory(a)
                self.assertEqual(len(files),720 if mode=='skills' else 1158)
                self.assertEqual(files,memory(b))
                for name in files:
                    self.assertTrue((a/name).read_bytes()==(b/name).read_bytes(),name)
