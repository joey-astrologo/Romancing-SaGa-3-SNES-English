import unittest
from tools import vervain as b,cartridge_audit
u,t=b.u,b.tests


class Fairies(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=b.base.read()
        cls.groups=u.groups(cls.before)
        cls.cart=u.trial()

    def test_samples(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        data=t.verify(self.cart,self.groups)
        samples=data.pop('samples')
        self.assertEqual(len(samples),41)
        self.assertEqual(samples['refuse']['choices'],['1 2'])
        self.assertEqual(samples['trick']['choices'],['0 2'])
        self.assertEqual(data,dict(records=103,events=71,pages=136,options=10,size=12560,
                                  blocks=2032,free4F=15808,pixels=133851,captured_records=70,
                                  screens=108,menus=7))
        shots=t.pictures()
        for key,_,names in b.SCENES:
            for name in names.split():
                self.assertIn((key,name),shots)
                self.assertTrue((u.folder(self.before,key)/(b.earlier(key,name)+'.png')).is_file(),(key,name))

    def test_sources(self):
        rows={r['line']:r for rr,_ in self.groups.values() for r in rr}
        self.assertEqual(set(rows),{n for lines in u.LINES.values() for n in lines})
        for color,n in zip('red white yellow blue green purple red'.split(),(41670,41679,41696,41713,41730,41747,41805)):
            self.assertIn(color+' butterfly',rows[n]['en'])
        self.assertNotEqual(rows[41670]['en'],rows[41805]['en'])
        for n in u.LIVE:
            self.assertEqual(rows[n]['en'].count('@'),1)
        for n in (31027,31035,31049):
            self.assertEqual(rows[n]['width'],9)
        for n,row in rows.items():
            for page in row['pages']:
                for line in page:
                    self.assertLessEqual(u.batch.width(line.replace('@','WWWWWWWW')),16*(row['width']-1),n)

    def test_tea(self):
        a,bound=t.residents_check.bounds(self.cart,0x6a3)
        t.tea(self.cart,a,bound)
        broken=bytearray(self.cart)
        broken[broken.index(u.h('2f4e'),a,bound)+2]=6
        with self.assertRaisesRegex(ValueError,'Tea jump'):
            t.tea(broken,a,bound)
        with self.assertRaisesRegex(ValueError,'Relative skip'):
            t.town.directory(self.cart,{0x6a3:self.groups[0x6a3]},bank='4F')

    def test_isolation(self):
        old,new=map(cartridge_audit.survey,(self.before,self.cart))
        for key in ('73','4D','75'):
            self.assertEqual(old[key],new[key])
        self.assertEqual(set(new['4F']['occupied'])-set(old['4F']['occupied']),
                         {f'{i:03X}' for i in set(u.LINES)|{0xbf9}})
        self.assertEqual(self.before[0x436ff1:0x437217],self.cart[0x436ff1:0x437217])
        self.assertEqual(t.residents_check.bounds(self.before,0x9ff),(0x436ff1,0x437217))
        with self.assertRaisesRegex(ValueError,'Existing selector'):
            u.field_blocks.edits(self.before,{0x9ff:u.town.compile_group(self.groups[0x9ff])},bank='4F')
