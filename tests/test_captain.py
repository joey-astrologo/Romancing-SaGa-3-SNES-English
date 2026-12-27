import unittest
from tools import samphire as b,cartridge_audit
u,t=b.u,b.tests


class Captain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=b.base.read()
        cls.groups=u.storage(cls.before)
        cls.cart=u.trial()

    def test_payments_and_pictures(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        data=t.verify(self.cart,self.groups)
        samples=data.pop('samples')
        self.assertEqual(len(samples),34)
        self.assertEqual(samples['volunteer']['wallet'],100)
        self.assertEqual(samples['accept']['wallet'],3100)
        for i in range(8):
            self.assertEqual(samples[f'bid{i}']['offers'],[0,3000,5000])
            self.assertEqual(samples[f'again{i}']['offers'],[5000])
            self.assertEqual(samples[f'again{i}']['wallet'],5100)
        self.assertEqual(data,dict(records=111,events=12,pages=135,options=8,size=8962,
                                  blocks=1704,free4F=8192,free73=1128,pixels=284882,
                                  captured_records=99,screens=201,menus=32))
        shots=t.pictures()
        for key,_,names in b.SCENES:
            for name in names.split():
                self.assertIn((key,name),shots)
                self.assertTrue((u.folder(self.before,key)/(b.earlier(key,name)+'.png')).is_file(),(key,name))

    def test_role_order_and_boundaries(self):
        rows={row['line']:row for group,_ in self.groups.values() for row in group}
        self.assertEqual(len(rows),108)
        self.assertEqual(len({row['number'] for row in rows.values()}),37)
        self.assertEqual(u.voices.TAGS[6:],('catalina','monica'))
        self.assertIn('Glad we see eye to eye.',rows[76758,6]['en'])
        self.assertIn('Thank you.',rows[76758,7]['en'])
        for invalid in ('[*male]Hi[*endmale]','[*male]Hello[*endfemale]','[*male]1[*endmale][*male]2[*endmale]'):
            with self.assertRaises(ValueError):
                u.voices.tagged(invalid)
        group=self.groups[0x5dc]
        a,z=t.residents_check.bounds(self.cart,0x5dc)
        self.assertEqual(u.voices.check_gates(self.cart,a,group),1)
        for pos,error in ((a+6,'Wrong speech skip'),(a+2,'Overlapping voice ranges')):
            damaged=bytearray(self.cart)
            damaged[pos]=1
            with self.assertRaisesRegex(ValueError,error):
                u.voices.check_gates(damaged,a,group)

    def test_control_integrity(self):
        a,z=t.residents_check.bounds(self.cart,0x5db)
        damaged=bytearray(self.cart)
        damaged[damaged.index(u.h('480103b80b00'),a,z)+3]^=1
        with self.assertRaisesRegex(ValueError,'Offer controls'):
            t.negotiation(damaged,a,z)
        old,new=map(cartridge_audit.survey,(self.before,self.cart))
        for key in ('4D','75'):
            self.assertEqual(old[key],new[key])
        self.assertEqual(old['73']['occupied']['5E3'],new['73']['occupied']['5E3'])
        self.assertEqual(set(new['73']['occupied'])-set(old['73']['occupied']),{'BF6'})
        self.assertEqual(set(new['4F']['occupied'])-set(old['4F']['occupied']),
                         {f'{i:03X}' for i in self.groups if i!=0xbf6})
        self.assertEqual([len(page) for page in u.sorcerer_group()[0][-1]['pages']],[3,2])
