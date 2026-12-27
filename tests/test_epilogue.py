import unittest
from tools import snowberry as b

u=b.u


class Epilogue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_automatic_routes(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        proof=b.tests.verify(self.cart)
        self.assertEqual([proof[k]for k in ('records','versions','scripts','pages','blocks','screens','pixels')],
                         [76,81,15,91,1481,104,134301])
        rows=proof['samples']
        self.assertEqual(set(rows),set(b.TITLES))
        self.assertEqual(len(rows),18)
        self.assertEqual({p['record'] for p in rows['king']},{32914,32939})
        self.assertEqual({p['record'] for p in rows['duke']},{32922,32947})
        self.assertEqual([p['record']for p in rows['shadow']],[32964,32979])
        self.assertEqual({entry[0]for entry in u.CASES.values()},set(range(8)))
        self.assertEqual(rows['return'][-2]['frames'],35)

    def test_live_sarah(self):
        from tools import quince,cartridge_audit
        start,end=b.tests.residents_check.bounds(self.cart,0xaf7)
        self.assertEqual(start>>16,0x61)
        masks=cartridge_audit.marker_set(quince.FIRST,self.cart[quince.TABLE:quince.TABLE+quince.SIZE])
        self.assertFalse(any(self.cart[m+1]==255 for m in masks))
        live=u.town.compile_group(u.groups(self.before)[0xaf7])
        with self.assertRaisesRegex(ValueError,'Live name cannot render in bank 4D'):
            u.field_blocks.edits(self.before,{0xaf7:live},bank='4D')

    def test_prestige_skips(self):
        data=bytearray(self.cart)
        start,end=b.tests.residents_check.bounds(data,0xafd)
        pos=data.index(u.h('33f0ce4e024e'),start,end)
        data[pos+6]-=1
        with self.assertRaisesRegex(ValueError,'Wrong ending branch'):
            b.tests.check_skips(data,u.groups(self.before))

    def test_names(self):
        self.assertEqual(b.tests.expected('baron')[0],(32421,0))
        self.assertEqual(b.tests.expected('marriage')[0],(32421,6))
        self.assertEqual(b.tests.expected('ellen')[0],(32609,1))
        self.assertEqual(b.tests.expected('sisters')[0],(32609,2))
