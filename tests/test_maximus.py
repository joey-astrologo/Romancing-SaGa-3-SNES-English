import unittest
from tools import papaya as b

u,t=b.u,b.tests


class Maximus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_tower(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        proof=t.verify(self.cart)
        self.assertEqual([proof[k]for k in ('records','versions','scripts','gates','pages','screens','pixels','menus','titles')],
                         [26,102,9,8,110,165,271180,2,336])
        cases=proof['samples']
        self.assertEqual(len(cases),29)
        self.assertEqual(cases['hero7']['changes'],[(0xf4d1,64,80)])
        self.assertEqual(cases['hold']['choices'],['0 2'])
        self.assertEqual(cases['decline']['changes'],[])
        self.assertEqual(cases['relics']['changes'],cases['bag']['changes'])

    def test_controls_in_original_caller(self):
        for i,signature in [(0x57,'36ce05119f4800030001001720'),(0x6a,'1e461738006b3570813571814f1f3a4119770b420b45'),
                            (0x5f,'4000010b364113a8f44f451213')]:
            a,z=t.bounds(self.cart,i)
            self.assertEqual(self.cart.count(u.h(signature),a,z),1)

    def test_titles(self):
        self.assertEqual(t.expected(4,1),(75683,1))
        self.assertEqual(t.expected(4,5),(75645,5))
        self.assertEqual(t.expected(7,5),(75688,'brother'))
        for role in (2,3):
            self.assertEqual(t.expected(role,6),(75645,6))
        self.assertEqual(t.expected(5,6),(75651,6))

    def test_wrong_slot_pointer(self):
        a,z=t.bounds(self.cart,0x5f)
        data=bytearray(self.cart)
        data[data.index(u.h('4500004e024e'),a,z)+1]=0x12
        with self.assertRaisesRegex(ValueError,'member address'):
            t.titles(data)

    def test_missing_stored_relic(self):
        log=list(t.trace(self.cart,u.folder(self.cart,'bag')))
        i=max(i for i,(_,tag,_)in enumerate(log)if tag=='account')
        f,tag,raw=log[i]
        pos=2*(80+44)
        log[i]=(f,tag,raw[:pos]+'00'+raw[pos+2:])
        with self.assertRaisesRegex(ValueError,'Relic outcome'):
            t.grants('bag',log)

    def test_gallery(self):
        pairs=list(b.comparisons())
        self.assertEqual(len(pairs),32)
        self.assertEqual(len({(k,s)for k,_,s in pairs}),len(pairs))
        for key,_,shot in pairs:
            for c in (self.before,self.cart):
                self.assertTrue((u.folder(c,key)/(shot+'.png')).is_file(),(key,shot))
