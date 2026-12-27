import unittest
from tools import lunaria as b,cartridge_audit
u,t=b.u,b.tests


class Recruits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=b.base.read()
        cls.groups=u.groups(cls.before)
        cls.cart=u.trial()

    def test_samples(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        data=t.verify(self.cart,self.groups)
        samples=data.pop('samples')
        self.assertEqual(len(samples),39)
        self.assertEqual(samples['full']['choices'],['1 2'])
        self.assertEqual(samples['yan']['choices'],['1 3','1 2'])
        self.assertEqual(data,dict(records=116,events=46,pages=163,options=51,size=13463,
                                   blocks=2377,free4F=29048,pixels=174292,captured_records=92,
                                   screens=118,menus=29))
        shots=t.pictures()
        for key,_,names in b.SCENES:
            for name in names.split():
                self.assertIn((key,name),shots)
                self.assertTrue((u.folder(self.before,key)/(b.earlier(key,name)+'.png')).is_file())

    def test_live_and_fixed(self):
        rows={row['line']:row for rr,_ in self.groups.values() for row in rr}
        for n,row in rows.items():
            for page in row['pages']:
                for line in page:
                    self.assertLessEqual(u.batch.width(line.replace('@','WWWWWWWW')),16*(row['width']-1),n)
        for n in u.LIVE:
            self.assertTrue(rows[n]['pages'][0][0].startswith('@, '))
        for n in u.BLADE:
            self.assertIn('Everfrost Blade',rows[n]['en'])
        self.assertEqual(rows[68628]['width'],9)
        self.assertEqual(len(rows[68916]['pages']),13)

    def test_conditional_landings(self):
        for event in (0xbc,0xce):
            a,z=t.residents_check.bounds(self.cart,event)
            target=a+6+self.cart[a+5]
            for (start,end),row in zip(((a+6,target-1),(target,z)),self.groups[event][0]):
                lines=self.cart[start:end].split(b'\x24')
                self.assertEqual(len(lines),len(row['pages'][0]))
                for data,text in zip(lines,row['pages'][0]):
                    self.assertEqual(u.batch.decode(data)[0],t.field_samples.latin.compose(text,u.batch.FONT)[0])
        with self.assertRaisesRegex(ValueError,'Relative skip crosses translated text'):
            t.town.directory(self.cart,{0xce:self.groups[0xce]},bank='4F')
        damaged=bytearray(self.cart)
        damaged[a+5]=1
        with self.assertRaisesRegex(ValueError,'Branch landing'):
            t.branches(damaged,a,z)

    def test_bank_isolation(self):
        old,new=map(cartridge_audit.survey,(self.before,self.cart))
        for key in ('73','4D','75'):
            self.assertEqual(old[key],new[key])
        self.assertEqual(set(new['4F']['occupied'])-set(old['4F']['occupied']),
                         {f'{i:03X}' for i in u.LINES})
        span=t.residents_check.bounds(self.cart,0x41d)
        with self.assertRaisesRegex(ValueError,'4F in use'):
            u.field_blocks.primula_bits(self.cart,[(*span,[span[0]])])
        with self.assertRaisesRegex(ValueError,'Bad 4F marker'):
            u.field_blocks.primula_bits(self.before,[(*span,[span[0]]*2)])
