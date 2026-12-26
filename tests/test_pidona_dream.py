import json
import sqlite3
import unittest
from contextlib import closing
from tools import pidona_dream_check as c

u,g=c.u,c.g


class OldTownDream(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=c.m.read()
        cls.info=g.event(cls.base)
        cls.cart=g.build(cls.base)

    def test_words(self):
        panels={n for key in u.ALL for page in c.screens(key).values()for n,*_ in page}
        self.assertEqual(set(g.SOURCES),panels)
        self.assertEqual(len(panels),13)
        with closing(sqlite3.connect((g.r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
            for n in panels:
                cells=json.loads(db.execute('select en_cells from messages where line=?',(n,)).fetchone()[0])
                expected=' '.join(' '.join(s for s in cells if not s.startswith('*')).split())
                pages=self.info['pages'][n]
                self.assertEqual(' '.join(row for page in pages for row in page),expected,n)
        self.assertEqual(len(self.info['pages'][67609]),3)
        self.assertEqual(self.info['pages'][67948],(('Where...are we?',),))

    def test_layout(self):
        self.assertEqual(g.r.sha(self.cart),u.SHA)
        self.assertEqual(set(self.info['events']),set(range(0x574,0x57c))|{0x567,0x570})
        self.assertEqual(g.q.validate_layer(g.q.p.read(),self.base,self.info),1916)
        self.assertEqual(self.cart[0x3b7ddf:0x3b8370],self.base[0x3b7ddf:0x3b8370])
        for n,(a,b)in self.info['events'].items():
            self.assertEqual(g.f.event_direct.SLOT.unpack_from(self.cart,g.f.slot(n)),(a&65535,0x4d,b&65535))
            if 0x574<=n<=0x578:
                self.assertEqual(self.cart[a:a+5],g.h('33ce3305')+bytes([0x7a if n==0x576 else 0x7b]))
        a,b=self.info['events'][0x570]
        self.assertIn(g.h('2b402a480003814b00172029'),self.cart[a:b])
        self.assertTrue(self.cart[a:b].endswith(g.h('2c2a0b492b104f07')))
        a,b=self.info['events'][0x567]
        self.assertIn(g.h('410019f34500062e2e2c282526'),self.cart[a:b])
        self.assertTrue(self.cart[a:b].endswith(g.h('272a2a2f4e022e2e480003ff3c0117204000100b39')))

    def test_guards(self):
        for a in (0x4dd998,0x3b8048,0x51b153,g.f.slot(0x570),g.q.HOOK):
            bad=bytearray(self.base)
            bad[a]^=1
            with self.subTest(address=a),self.assertRaisesRegex(ValueError,'Expected Marigold'):
                g.event(bad)
        with self.assertRaisesRegex(ValueError,'Ink'):
            c.ink(c.ROOT/'decline/trial','join',self.info)
        with self.assertRaisesRegex(ValueError,'Ink'):
            c.ink(c.ROOT/'rent-order/trial','rent',self.info)

    def test_inputs(self):
        for key in u.ALL:
            lo,a,_=u.inputs(key,False)
            _,b,_=u.inputs(key,True)
            self.assertEqual(len(a),len(b))
            self.assertEqual(a[:lo],u.inputs('walk',False)[1][:lo])
            self.assertEqual(not u.flags(key),key=='walk'or key in u.STREET)
            taps=[]
            if key in u.STREET and key!='neighbor'and u.STREET[key][3]:
                taps=[u.STREET[key][3]]
            elif key in u.CHARL:
                taps=[140180,140395]
            self.assertEqual([i for i in range(lo,len(a))if a[i]!=b[i]],[t+j for t in taps for j in range(3)])
        _,dream,_=u.inputs('dream',True)
        self.assertEqual(dream[:145500],u.s.inputs('enter',True)[1])

    def test_evidence(self):
        self.assertEqual(c.verify(),dict(pairs=16,ticks=162802,panels=30,marks=372))
        self.assertEqual(c.gallery(),(u.ROOT/'index.html').read_text())
        self.assertEqual(c.probes(),dict(selectors=3072,cursors=74184,marks=4085))
