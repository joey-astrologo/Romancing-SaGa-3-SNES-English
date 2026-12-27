import unittest
from tools import professor as u,professor_check as t,elder as b,residents_check


class Professor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=b.base.read()
        cls.groups=u.storage(cls.before)
        cls.cart=u.trial()

    def test_dialogue(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        data=t.verify(self.cart,self.groups)
        samples=data.pop('samples')
        self.assertEqual(len(samples),27)
        self.assertEqual(data,dict(records=73,events=17,pages=93,options=2,size=6914,blocks=1255,
                                   free4F=768,free4D=8392,pixels=128969,captured_records=67,screens=97,menus=4))
        self.assertEqual(samples['dance']['first_pause'],[3601,3611])
        shots=t.pictures()
        for k,_,old,new in b.comparisons():
            self.assertIn((k,new),shots)
            self.assertTrue((u.folder(self.before,k)/(old+'.png')).is_file(),(k,old))

    def test_records(self):
        ids=set(sum(u.LINES.values(),()))
        self.assertEqual(len(ids-{81971,82273}),111)
        self.assertEqual(len(u.DANCE),63)
        rows=[r for g,_ in self.groups.values() for r in g]
        self.assertEqual({n for r in rows for n in r.get('ids',(r['number'],))},ids)
        for n in (81971,82273):
            self.assertEqual(len([r for r in rows if r['number']==n]),1)
        for i,v in u.REPLACE.items():
            self.assertEqual(self.before[0x410000+i*5:0x410005+i*5],v)
            lo,hi=residents_check.bounds(self.before,i)
            self.assertEqual(self.cart[lo:hi],self.before[lo:hi])

    def test_changed_cue(self):
        script=self.groups[0x7a6]
        c=bytearray(self.cart)
        a,b=residents_check.bounds(c,0x7a6)
        c[c.index(u.h('2b0f'),a,b)+1]^=1
        with self.assertRaisesRegex(ValueError,'Dance commands'):
            t.performance(c,script)
        with self.assertRaisesRegex(ValueError,'Wrong field control'):
            t.town.directory(c,{0x7a6:script},bank='4D')

    def test_guarded_storage(self):
        script=u.town.compile_group(self.groups[0x5c5])
        with self.assertRaisesRegex(ValueError,'Existing selector'):
            u.field_blocks.edits(self.before,{0x5c5:script},bank='4D')
        with self.assertRaisesRegex(ValueError,'Cue outside line'):
            u.field_blocks.Script().row('Hi',9,cues={2:b'\x24'})
