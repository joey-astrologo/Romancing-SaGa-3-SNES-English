import unittest
from tools import seafoam as b,cartridge_audit
u,t=b.u,b.tests


class Launch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=b.base.read()
        cls.groups=u.storage(cls.before)
        cls.cart=u.trial()

    def test_timing_item_and_dialogue(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        data=t.verify(self.cart,self.groups)
        self.assertEqual(len(data.pop('samples')),18)
        self.assertEqual(data,dict(records=26,events=7,pages=35,options=0,size=2532,
                                  blocks=390,free4F=5560,pixels=62346,
                                  captured_records=26,screens=53,menus=0))
        shots=t.pictures()
        self.assertEqual(len({n for numbers in u.LINES.values() for n in numbers}),15)
        for key,_,names in b.SCENES:
            for name in names.split():
                self.assertIn((key,name),shots)
                self.assertTrue((u.folder(self.before,key)/(name+'.png')).is_file())

    def test_shared_and_individual_voices(self):
        group=self.groups[0x5f1]
        rows=[row for row in group[0] if row['roles']]
        self.assertEqual([list(row['roles']) for row in rows],[[0],[1],[2],[3],[4,5,6,7]])
        self.assertIn('purchased',rows[2]['en'])
        self.assertEqual(rows[0]['en'],rows[-1]['en'])
        a,z=t.residents_check.bounds(self.cart,0x5f1)
        damaged=bytearray(self.cart)
        damaged[damaged.index(u.h('33a9474e024e'),a,z)+2]=0x46
        with self.assertRaisesRegex(ValueError,'Wrong voice order'):
            u.voices.check_gates(damaged,a,group)
        with self.assertRaisesRegex(ValueError,'Missing speaker'):
            u.voices.tagged('[*julian]Hi[*endjulian][*female]Hi[*endfemale]')

    def test_partial_selector(self):
        old,new=map(cartridge_audit.survey,(self.before,self.cart))
        for key in ('4D','75','73'):
            self.assertEqual(old[key],new[key])
        self.assertEqual(set(new['4F']['occupied'])-set(old['4F']['occupied']),
                         {f'{i:03X}' for i in self.groups})
        self.assertEqual(self.before[0x2f892c:0x2f899e],self.cart[0x2f892c:0x2f899e])
        a,z=t.residents_check.bounds(self.cart,0x5f4)
        self.assertEqual(self.cart[a:a+40],self.before[0x2f892c:0x2f892c+40])
        self.assertEqual(self.groups[0x5f2][1],u.h('0bf5'))
