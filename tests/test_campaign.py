import unittest
from tools import lychee as b,story_space as s,story_space_check as space,cartridge_audit as audit

u,t=b.u,b.tests


class Campaign(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_events(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        proof=t.verify(self.cart)
        self.assertEqual([proof[k]for k in ('probes','selectors','scripts','records','pages','blocks',
                                           'screens','menus','pixels','earlier')],
                         [398856,3072,20,28,35,735,51,13,77566,32])
        self.assertEqual(len(proof['samples']),25)
        for k in u.BRIEFS:
            self.assertEqual(proof['samples'][k]['choices'],['2 4'])
        self.assertEqual(proof['samples']['standby']['choices'],['3 4'])
        for k,_,a,z in b.comparisons():
            self.assertTrue((u.folder(self.before,k)/(a+'.png')).is_file(),(k,a))
            self.assertTrue((u.folder(self.cart,k)/(z+'.png')).is_file(),(k,z))

    def test_reader(self):
        self.assertEqual(space.even_verify(space.even_synthetic())['hits'],
                         {'46':10240,'48':13312,'4A':11264,'56':8192,'62':9986,'6C':8192,'74':7683,'7A':9216})
        self.assertEqual(sum(z-a for gaps in s.extra_gaps().values()for a,z in gaps),147128)
        for addr in (s.EVEN_CODE,s.EVEN_GATE,0x415849,s.CODE,s.BRANCH,s.previous.CODE+8):
            with self.subTest(addr=addr):
                bad=bytearray(self.cart)
                bad[addr]^=1
                with self.assertRaises(ValueError):
                    s.check_reader(bytes(bad))

    def test_storage(self):
        pools=audit.survey(self.cart)
        self.assertEqual(sum(v['available']for v in pools.values()),158632)
        self.assertEqual(max(v['largest']for v in pools.values()),2584)
        self.assertEqual(len(pools),17)
        with self.assertRaisesRegex(ValueError,'reader'):
            u.field_blocks.edits(self.before,{},bank='46')
        bad=bytearray(self.cart)
        bad[s.EXTRA['46'].TABLE]^=1
        with self.assertRaises(ValueError):
            audit.survey(bytes(bad))

    def test_award(self):
        initial=(175).to_bytes(336,'little')
        paid=(10000).to_bytes(2,'little')+(10175).to_bytes(334,'little')
        t.account('war',(initial,paid))
        for i in (0,2,5,6,335):
            damaged=bytearray(paid)
            damaged[i]^=1
            with self.assertRaisesRegex(ValueError,'Account'):
                t.account('war',(initial,damaged))
