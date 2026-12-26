"""Regression coverage for the start of Gon's rescue."""
from contextlib import closing
import json
import sqlite3
import unittest

from tools import foxglove_check as c

u,g=c.u,c.g


class WhereIsGon(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b=g.a.read()
        cls.info=g.layer(cls.b)
        cls.cart=g.combined(cls.b)

    def test_words(self):
        seen={(n,i)for key in u.ALL for n,i,x,y in c.panels(key).values()}
        replies=c.q.pages(self.b)
        self.assertEqual({n for n,i in seen},set(replies)|(set(g.PAGES)-{66867,66954}))
        self.assertEqual(len({n for n,i in seen}),15)
        self.assertEqual({n for n,i in seen if i==1},{66544,66819,66932})
        self.assertEqual(set(replies[66544]),set(range(8)))
        self.assertEqual(set(replies[66505]),set(range(8)))
        with closing(sqlite3.connect((g.r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
            for n,raw in db.execute('select line,en_cells from messages where line between 66505 and 66954'):
                cells=json.loads(raw)
                if n in (66505,66544):
                    for i,hero in zip(g.f.SPEAKERS,g.f.HEROES):
                        source=cells[cells.index('*'+hero)+1:cells.index('*end'+hero)]
                        text=' '.join(row for page in replies[n][i]for row in page)
                        self.assertEqual(text,' '.join(' '.join(x for x in source if not x.startswith('*')).split()))
                elif n==66637 or n in g.PAGES:
                    expected=replies[n]if n==66637 else g.PAGES[n]
                    text=' '.join(row for page in expected for row in page)
                    self.assertEqual(text,' '.join(' '.join(x for x in cells if not x.startswith('*')).split()))
        self.assertEqual(g.PAGES[66873][0][-1],"Where's Gon?")

    def test_storage(self):
        self.assertEqual(g.r.sha(self.cart),u.SHA)
        self.assertEqual(g.p.validate_layer(self.b,self.info),2922)
        self.assertEqual(self.info['events'],{0x554:(0x4f9008,0x4f94f4),0x54f:(0x4f9818,0x4f998a),
                                              0x550:(0x4fa5b0,0x4faa8b),0x551:(0x4f8f58,0x4f8f85)})
        self.assertEqual(self.b[0x3b7057:0x3b77b2],self.cart[0x3b7057:0x3b77b2])
        self.assertEqual(self.b[0x44729a:0x44749f],self.cart[0x44729a:0x44749f])
        for n,(a,b)in self.info['events'].items():
            self.assertEqual(g.f.event_direct.SLOT.unpack_from(self.cart,g.f.slot(n)),(a&65535,0x4f,b&65535))
            self.assertEqual(self.cart[b],0)
        self.assertEqual(self.cart[0x4f8f7b:0x4f8f85],g.h('4500062e2e4000100b39'))
        self.assertEqual(self.cart[0x4f94de:0x4f94f4],self.b[0x3b779c:0x3b77b2])
        self.assertEqual([len(self.info['parts'][n]['marks'])for n in sorted(self.info['events'])],[63,242,4,219])

    def test_inputs(self):
        lo,tape,shots=u.inputs('walk')
        self.assertEqual(lo,0)
        self.assertEqual(tape[:139960],u.s.inputs('walk',True)[1][:139960])
        self.assertEqual(u.edits('walk'),{})
        self.assertEqual(u.edits('slow'),{})
        for key in u.ALL:
            start,data,images=u.inputs(key)
            self.assertEqual(data[:start],tape[:start])
            self.assertEqual(len(images),len(c.panels(key))+(3 if key=='walk'else 0))
            for t in c.panels(key):
                self.assertIn(t,images)
                self.assertEqual(data[t+19:t+24],g.h('ff080808ff'))
        with self.assertRaisesRegex(ValueError,'Unknown cellar'):
            u.inputs('other')

    def test_guards(self):
        for address in (0x3b7491,0x3b75f6,0x44729a,g.f.slot(0x554),0x4f9008,0x7451bb):
            bad=bytearray(self.b)
            bad[address]^=1
            with self.subTest(address=address),self.assertRaisesRegex(ValueError,'Expected Anemone'):
                g.layer(bad)
        with self.assertRaisesRegex(ValueError,'Repeated glyph'):
            g.p.validate_layer(self.b,{**self.info,'marks':self.info['marks']*2})
        wrong=c.q.pages(self.b)
        wrong[66505][1]=wrong[66505][0]
        with self.assertRaisesRegex(ValueError,'66505'):
            c.ink(u.ROOT/'walk/trial','walk',wrong)
        with self.assertRaisesRegex(ValueError,'Wrong event overlay'):
            c.verify(image=self.b)

    def test_emulator(self):
        self.assertEqual(c.verify(),dict(pairs=17,ticks=216945,panels=280,marks=528))
        self.assertEqual(c.probes(),dict(selectors=3072,marks=528,branches=276,bank=74184))
        self.assertEqual(c.gallery(),(u.ROOT/'index.html').read_text())
