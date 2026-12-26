import json
import sqlite3
import unittest
from contextlib import closing
from tools import pidona_story_check as c

u,g=c.u,c.g


class OldTown(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=g.verbena.read()
        cls.info=g.event(cls.base)
        cls.cart=g.build(cls.base)

    def test_steam(self):
        panels={n for key in u.ALL for page in c.screens(key).values()for n,*_ in page}
        self.assertEqual(set(g.SOURCES),panels)
        self.assertEqual(len(panels),20)
        with closing(sqlite3.connect((g.r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
            for n in panels:
                cells=json.loads(db.execute('select en_cells from messages where line=?',(n,)).fetchone()[0])
                for hero,role in zip(g.f.HEROES,g.f.SPEAKERS):
                    if n in g.VOICES:
                        tag='female'if n==67228 and role>=4 else hero
                        text=cells[cells.index('*'+tag)+1:cells.index('*end'+tag)]
                        pages=self.info['voices'][n,role]
                    else:
                        text,pages=cells,self.info['pages'][n]
                    expected=' '.join(' '.join(s for s in text if not s.startswith('*')).split())
                    self.assertEqual(' '.join(row for page in pages for row in page),expected,(n,role))
        self.assertEqual(len(self.info['voices']),24)
        self.assertEqual(len(self.info['voices'][67165,1]),2)
        self.assertEqual(self.info['pages'][67464],self.info['pages'][67502])

    def test_storage(self):
        self.assertEqual(g.r.sha(self.cart),u.SHA)
        self.assertEqual(set(self.info['events']),set(range(0x557,0x560))|{0x562,0x563,0x564})
        self.assertEqual(g.q.validate_layer(g.q.p.read(),self.base,self.info),3986)
        self.assertEqual(self.cart[0x3b77c5:0x3b7d86],self.base[0x3b77c5:0x3b7d86])
        for n,(lo,hi)in self.info['events'].items():
            self.assertEqual(g.f.event_direct.SLOT.unpack_from(self.cart,g.f.slot(n)),(lo&65535,0x4d,hi&65535))
        for n in (0x54e,0x554,0x560,0x561,0x565):
            a=g.f.slot(n)
            self.assertEqual(self.cart[a:a+5],self.base[a:a+5])
        lo,hi=self.info['events'][0x55f]
        self.assertIn(g.h('272a2f05604e022e2e28'),self.cart[lo:hi])
        self.assertTrue(self.cart[lo:hi].endswith(g.h('2a2a410019f3450006056245000505630564')))

    def test_guards(self):
        for pos in (0x4dc558,0x51b0f7,0x3b78b0,g.f.slot(0x55a),g.q.HOOK):
            bad=bytearray(self.base)
            bad[pos]^=1
            with self.subTest(pos=pos),self.assertRaisesRegex(ValueError,'Expected Verbena'):
                g.event(bad)
        with self.assertRaisesRegex(ValueError,'Ink'):
            c.ink(c.ROOT/'wait/trial','role1',self.info)
        with self.assertRaisesRegex(ValueError,'Ink'):
            c.ink(c.ROOT/'role0/trial','role1',self.info)

    def test_inputs(self):
        self.assertEqual(u.flags('walk'),{})
        for key in u.ALL:
            a,b=(u.inputs(key,v)[1]for v in (False,True))
            expect=[]
            if key in ('role1','enter','five','six'):
                expect.extend(range(142000,142003))
            if key in ('five','six'):
                expect.extend(range(142970,142973))
            self.assertEqual([i for i,(x,y)in enumerate(zip(a,b))if x!=y],expect)
            self.assertTrue(all(a[i]==255 and b[i]==8 for i in expect))
            self.assertEqual(a[:u.DOOR],u.inputs('walk',False)[1][:u.DOOR])
        self.assertEqual(set(u.flags('role1')),{0xf489,0xf4c4,0xf4c5,0xf4be})

    def test_pairs(self):
        self.assertEqual(c.verify(),dict(pairs=21,ticks=198576,panels=174,marks=737))
        self.assertEqual(c.gallery(),(c.ROOT/'index.html').read_text())
        self.assertEqual(c.probes(),dict(selectors=3072,cursors=74184,marks=3304))

    def test_joined(self):
        from tools import marigold_trial as m
        self.assertEqual(c.joined(),dict(pairs=21,ticks=198576,panels=174,marks=737))
        root=m.FINAL/'story'
        self.assertEqual(c.gallery(root),(root/'index.html').read_text())
