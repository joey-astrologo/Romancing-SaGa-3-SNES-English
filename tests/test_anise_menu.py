from unittest import TestCase
from tools import anise_menu as m


class AniseMenu(TestCase):
    def test_menu_only(self):
        parent=m.base()
        names=m.sources(parent)
        self.assertEqual([names[i]for i in (8,9,17,24,32)],['Leonid','Young boy','Minstrel','Bai Meiniang','Tyrese'])
        self.assertEqual(max(m.h.shop_prompts.batch.width(name)for name in names.values()),67)
        self.assertEqual(len(names),25)
        self.assertEqual([(p,len(data))for p,data in m.edits(parent)],
                         [(0x5d9053,4),(0x5e709b,1),(0x4b8000,118),(0x4b8200,12800)])
        image=m.apply(parent)
        self.assertEqual(m.r.sha(image),m.SHA)
        for i in m.SLOTS:
            start=m.START+(i-7)*512
            self.assertEqual(image[start:start+512],m.tiles(names[i]))
            self.assertEqual(image[start+384:start+512],bytes(128))
        self.assertEqual(parent[:0xffdc],image[:0xffdc])
        self.assertEqual(parent[0xffe0:0x400000],image[0xffe0:0x400000])

    def test_reject_conflicts(self):
        source=m.base()
        for p in (0x52a30,0x5d9053,0x5e709b,0x4b8000,0x4bb3ff,0x0b8000,0x3d15_80):
            with self.subTest(address=hex(p)):
                modified=bytearray(source)
                modified[p]^=1
                with self.assertRaises(ValueError):
                    m.edits(modified)
        modified=bytearray(source)
        modified[0x4bb400:0x4bb404]=bytes.fromhex('2201814b')
        with self.assertRaises(ValueError):
            m.edits(modified)

    def matrix(self,result):
        self.assertEqual(result['sweep']['states'],7343)
        self.assertEqual(result['sweep']['frames'],70)
        self.assertEqual(result['sweep']['beam'],12304)
        self.assertEqual(sorted(result['sweep']['slots']),list(range(7,42)))
        self.assertEqual(set(result['detailed']),{7,8,9,17,24,32,37,41})
        for detail in result['detailed'].values():
            self.assertEqual((detail['states'],detail['beam'],detail['frames']),(2681,4952,46))
            self.assertEqual(len(detail['images']),10)
        for n in [7,37]:
            self.assertEqual(result['detailed'][n]['clocks'],[0,0])

    def test_standalone(self):
        parent=m.base()
        self.matrix(m.verify(m.ROOT/'checked',parent,m.apply(parent)))

    def test_joined(self):
        from tools import anise as a
        original=a.read('no-roster')
        result=m.verify_joined(a.ROOT/'roster',original,a.read())
        self.matrix(result)
        self.assertEqual(result['trial'],m.FIRST)
        self.assertEqual(result['heroes']['legacy']['different'],379)
        for k in ('default','custom'):
            self.assertEqual(result['heroes'][k]['different'],0)

    def test_clean(self):
        from tools import anise as a
        original=a.read('no-roster')
        clean=m.apply(original,clean=True)
        self.assertEqual(m.r.sha(clean),m.CLEAN)
        self.assertEqual(clean[0x5d9053:0x5d905a],original[0x5d9053:0x5d905a])
        self.assertEqual(clean[0x5d901a:0x5d901c],bytes.fromhex('b03e'))
        self.assertEqual(clean[0x5d905a:0x5d905e],bytes.fromhex('5c00804b'))
        guarded=bytearray(original)
        guarded[0x5d905a]^=1
        with self.assertRaises(ValueError):
            m.apply(guarded,clean=True)
        result=m.verify_joined(m.ROOT/'clean',original,clean)
        self.matrix(result)
        self.assertTrue(all(v==dict(screens=6,different=0,states=960)for v in result['heroes'].values()))
        compare=m.compare_hooks(a.ROOT/'roster',m.ROOT/'clean',original,a.read(),clean)
        self.assertEqual(sum(len(case['frames'])for case in compare.values()),115)
