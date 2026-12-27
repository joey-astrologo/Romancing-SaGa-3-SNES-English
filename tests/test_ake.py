import unittest
from tools import guava as b

u,t=b.u,b.tests


class Ake(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_scenes(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        proof=t.verify(self.cart)
        self.assertEqual([proof[k]for k in ('records','versions','scripts','gates','pages','screens','pixels','menus')],
                         [12,24,7,1,26,41,35589,5])
        samples=proof['samples']
        self.assertEqual(len(samples),19)
        self.assertEqual(samples['natural']['alias'],'Sherbert')
        self.assertEqual([samples[f'roll{i}']['alias']for i in range(8)],list(t.ALIASES))
        self.assertEqual(samples['full']['requests'],['6B4'])
        self.assertEqual(samples['road']['changes'],samples['dock']['changes'])

    def test_alias_skip(self):
        lines,_=u.voices.directory(u,self.cart,u.groups(self.before))
        a,z=t.residents_check.bounds(self.cart,0x8d1)
        data=bytearray(self.cart)
        data[data.index(u.h('4520214e024e'),a,z)+6]-=1
        with self.assertRaisesRegex(ValueError,'Alias skip'):
            t.dispatch(data,lines)

    def test_wrong_recruit(self):
        log=t.trace(self.cart,u.folder(self.cart,'roll1'))
        wrong=[(f,k,v.replace('2212','2112') if k=='members' else v)for f,k,v in log]
        with self.assertRaisesRegex(ValueError,'Recruited alias'):
            t.roster(wrong,'roll1')

    def test_full_bag_keeps_root(self):
        log=list(t.trace(self.cart,u.folder(self.cart,'full')))
        i=max(i for i,(_,tag,_)in enumerate(log)if tag=='account')
        f,tag,raw=log[i]
        log[i]=(f,tag,raw[:32]+'ff00'+raw[36:])
        with self.assertRaisesRegex(ValueError,'Trade inventory'):
            t.account(log,'full')

    def test_gallery(self):
        self.assertEqual(len(list(b.comparisons())),25)
        for key,_,left,right in b.comparisons():
            self.assertTrue((u.folder(self.before,key)/(left+'.png')).is_file(),(key,left))
            self.assertTrue((u.folder(self.cart,key)/(right+'.png')).is_file(),(key,right))
