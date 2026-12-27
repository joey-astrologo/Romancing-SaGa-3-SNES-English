import unittest
from tools import harebell as b,story_space as s,story_space_check as space,cartridge_audit as audit

u=b.u


class Minstrel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_pages_and_choices(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        proof=b.tests.verify(self.cart)
        self.assertEqual([proof[k] for k in ('probes','selectors','records','events','screens','pixels')],
                         [242696,3072,35,11,60,126121])
        self.assertEqual(len(proof['samples']),15)
        self.assertEqual(sum(proof['hits'].values()),1498)
        for k,_,a,z in b.comparisons():
            self.assertTrue((u.folder(self.before,k)/(a+'.png')).is_file(),(k,a))
            self.assertTrue((u.folder(self.cart,k)/(z+'.png')).is_file(),(k,z))

    def test_reader(self):
        self.assertEqual(space.verify(space.synthetic())['hits'],
                         {'61':11264,'67':8703,'6D':7839,'71':8192,'7D':11391})
        self.assertEqual(sum(z-a for gaps in s.gaps().values()for a,z in gaps),89712)
        for addr in (s.CODE,s.BRANCH,s.previous.CODE+8,0x415841):
            with self.subTest(addr=addr):
                bad=bytearray(self.cart)
                bad[addr]^=1
                with self.assertRaises(ValueError):
                    s.check_reader(bytes(bad))

    def test_remaining_space(self):
        # A disposable transaction in each region, including the old 73
        # quarter-slice writer, must survive the combined allocation audit.
        info=audit.survey(self.cart)
        sample=u.field_blocks.Script()
        sample.row('A',9)
        self.assertEqual(len(info),9)
        self.assertEqual(sum(v['available'] for v in info.values()),97760)
        edits=[]
        for i,k in enumerate(info):
            with self.subTest(region=k):
                edits.extend(u.field_blocks.edits(self.cart,{0x7b3+i:sample},bank=k,survey=info))
        cart=u.checkpoint.compose(self.cart,b.SHA,edits)
        updated=audit.survey(cart)
        for i,k in enumerate(info):
            a,z=updated[k]['occupied'][f'{0x7b3+i:03X}']
            self.assertEqual(cart[a:z+1],sample.data+b'\0')
            self.assertEqual(updated[k]['marks'],info[k]['marks']+1)

    def test_storage(self):
        self.assertEqual(self.before[0x3a0000:0x3d0000],self.cart[0x3a0000:0x3d0000])
        self.assertEqual(self.before[0x410000:0x410000+5*0x8c1],self.cart[0x410000:0x410000+5*0x8c1])
        self.assertEqual(self.before[0x410000+5*0x8cc:0x413c00],self.cart[0x410000+5*0x8cc:0x413c00])
        broken=bytearray(self.cart)
        broken[s.REGIONS['71'].TABLE]|=1
        with self.assertRaisesRegex(ValueError,'marker'):
            audit.survey(bytes(broken))
        with self.assertRaises(ValueError):
            s.install(self.cart)
        with self.assertRaisesRegex(ValueError,'reader'):
            u.field_blocks.edits(self.before,{},bank='61')
