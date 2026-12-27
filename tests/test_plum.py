import unittest
from tools import plum as b,smiths_gate as gate,residents_check
u=b.smiths


class Plum(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=u.trial()
        cls.before=u.base.read()

    def test_review(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        _,_,pairs,_,data=b.review(self.cart)
        self.assertEqual(len(pairs),37)
        for title,a,z in pairs:
            self.assertTrue(a.is_file() and z.is_file(),title)
        smiths,inn=data['smiths'],data['inn']
        self.assertEqual((smiths['records'],smiths['screens'],smiths['probes'],smiths['menus']),(27,42,3096,17))
        self.assertEqual((inn['records'],inn['screens'],inn['pixels']),(7,24,17728))
        self.assertEqual(smiths['samples']['armorlate']['menu_delay'],15)
        self.assertEqual(len(set(sum(b.LINES.values(),()))),34)

    def test_wrong_loop_entry(self):
        bad=bytearray(self.cart)
        entries,_=u.town.archive()
        for i in (0xa77,0xa8f):
            pc=entries[i]['start']+u.original(i).index(u.h('33b155'))+2
            bad[pc]^=1
            with self.assertRaisesRegex(ValueError,'workshop control'):
                b.smiths_check.sources(self.before,bad)
            bad[pc]^=1

    def test_equipment(self):
        self.assertEqual(len(set(u.WEAPONS+u.ARMOR)),41)
        self.assertEqual(len(u.recipes()),22)
        self.assertEqual(u.recipes()[0xd9],0xf2)
        self.assertEqual(u.recipes()[0xc],0xb)
        for i in gate.HELPERS:
            a,_,labels=gate.targets(self.cart,i)
            bad=bytearray(self.cart)
            bad[a+8]=0
            with self.assertRaisesRegex(ValueError,'Item span'):
                gate.targets(bad,i)

    def test_grant(self):
        for i in (0xa89,0xaa5):
            a,z=residents_check.bounds(self.cart,i)
            bad=bytearray(self.cart)
            bad[self.cart.index(u.h('4220'),a,z)+3]^=1
            with self.assertRaisesRegex(ValueError,'Craft grant'):
                b.smiths_check.controls(bad,i)

    def test_old_and_extended_guard(self):
        from tools import primula_names
        primula_names.check_installed(self.before)
        primula_names.check_installed(self.cart)
        for p in (gate.CODE,gate.TABLE,gate.GATE):
            bad=bytearray(self.cart)
            bad[p]^=1
            with self.assertRaisesRegex(ValueError,'Quince reader'):
                primula_names.check_installed(bad)
