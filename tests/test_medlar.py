import unittest
from tools import medlar as b,medlar_scene as u,field_inventory as audit,town_choices as town


class Medlar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.after=u.build(cls.before)

    def test_archive_and_selector(self):
        archive,_=town.archive()
        self.assertTrue(archive[u.HELPER]['empty'])
        self.assertFalse(any(u.HELPER in args for row in archive for op,args,_ in row.get('ops',())
                             if op in (-1,-2,0x30)))
        spans=audit.spans(self.after)
        self.assertEqual(spans[0x978],(0x614118,0x614122))
        self.assertEqual(spans[0x4e3],(0x613fb0,0x614110))
        a,z=spans[0x49f]
        self.assertEqual(self.after[a:z],self.before[a:u.CUE]+u.h('09784e01502b17')+self.before[u.CUE+7:z])

    def test_grail(self):
        raw,_=u.source()
        self.assertEqual(self.before[0x3b50aa+97:0x3b50aa+107],raw[46173].removesuffix(b'\x2c'))
        orig=self.before[u.GRAIL:u.GRAIL+144]
        self.assertEqual(self.after[0x613fb0:0x613fba],orig[:10])
        self.assertTrue(self.after[0x613fb0:0x614110].endswith(orig[82:]))
        self.assertEqual(orig[10:82],raw[46151])

    def test_residuals(self):
        old,counts=audit.scan(self.before)
        new,updated=audit.scan(self.after)
        self.assertEqual(counts,dict(selected=1249,candidates=69390,marked=67572))
        self.assertEqual(updated,dict(selected=1250,candidates=69434,marked=67631))
        self.assertEqual([len(old.pop(i)) for i in [0x49f,0x4e3]],[3,58])
        self.assertEqual(new,old)

    def test_both_routes(self):
        _,_,pairs,_,data=b.review(self.after)
        self.assertEqual(len(pairs),16)
        self.assertEqual(sum(data[k]['pixels'] for k in u.CASES),10096)
        self.assertEqual(sum(data[k]['frames'] for k in u.TICKS),8587)
        for k in ('direct','other'):
            a,z=data[k]['exits']
            self.assertEqual(z-a,32)

    def test_guard(self):
        bad=bytearray(self.before)
        bad[u.CUE]^=1
        with self.assertRaisesRegex(ValueError,'Missing forest scream'):
            u.changes(bad)
