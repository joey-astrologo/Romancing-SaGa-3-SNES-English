import json
import sqlite3
import unittest
from contextlib import closing
from tools import pidona_watch_check as c

u,g=c.u,c.g


class BedsideWatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=g.jonquil.read()
        cls.info=g.event(cls.base)
        cls.cart=g.build(cls.base)

    def test_words(self):
        pages=self.info['pages']
        seen={(n,i)for rows in c.screens().values()for n,i,x,y in rows}
        self.assertEqual(seen,{(n,i)for n,p in pages.items()for i in range(len(p))})
        self.assertEqual(len({n for n,i in seen}),16)
        self.assertEqual(set(pages),{n for n,i in seen}|{67393})
        self.assertFalse(pages[67393])
        with closing(sqlite3.connect((g.r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
            for n,source in db.execute('select line,en_cells from messages where line between 67270 and 67450'):
                en=' '.join(' '.join(cell for cell in json.loads(source)if not cell.startswith('*')).split())
                self.assertEqual(' '.join(row for page in pages[n]for row in page),en,n)
        self.assertEqual(len(self.info['pauses']),16)
        self.assertEqual([len(pages[n])for n in (67270,67425,67441,67450)],[4,3,3,2])

    def test_storage(self):
        self.assertEqual(g.r.sha(self.cart),u.SHA)
        self.assertEqual(g.q.validate_layer(g.q.p.read(),self.base,self.info),1861)
        self.assertEqual(self.info['events'],{0x560:(0x4d6310,0x4d6694),0x561:(0x4db558,0x4db917)})
        self.assertEqual(self.base[0x437baa:0x437ce2],self.cart[0x437baa:0x437ce2])
        self.assertEqual(self.base[0x3b79de:0x3b8182],self.cart[0x3b79de:0x3b8182])
        for n,(a,b)in self.info['events'].items():
            self.assertEqual(g.f.event_direct.SLOT.unpack_from(self.cart,g.f.slot(n)),(a&65535,0x4d,b&65535))
        self.assertEqual(self.cart[0x4d668f:0x4d6695],g.h('056136b70d00'))
        self.assertEqual(self.cart[0x4db914:0x4db918],g.h('35b58200'))
        self.assertEqual(self.cart[0x3b7fab:0x3b7fb2],g.h('0561057236b70e'))
        self.assertEqual(self.cart[self.info['starts'][67327]],0x24)
        a=self.info['starts'][67402]
        self.assertEqual(self.cart[a:0x4db610],self.cart[0x437c36-(0x4db610-a):0x437c36])

    def test_inputs(self):
        for key in u.ALL[1:]:
            lo,before,_=u.inputs(key,False)
            _,after,_=u.inputs(key,True)
            self.assertEqual(before[:lo],u.inputs('walk',False)[1][:lo])
            self.assertEqual(len(before),len(after))
            taps=list(u.EXTRA)+([]if key=='same'else[147893,147900])
            self.assertEqual([i for i in range(len(before))if before[i]!=after[i]],
                             sorted(u.at(key,t)+j for t in taps for j in range(3)))
        with self.assertRaisesRegex(ValueError,'Unknown watch'):
            u.inputs('wrong',True)

    def test_guards(self):
        for a in (0x4d6310,0x4db558,0x3b7a00,0x437baa,g.f.slot(0x561),g.q.TABLE,g.q.HOOK):
            bad=bytearray(self.base)
            bad[a]^=1
            with self.subTest(address=a),self.assertRaisesRegex(ValueError,'Expected Jonquil'):
                g.event(bad)
        wrong={**self.info,'pages':{**self.info['pages'],67327:(('(sob)',),)}}
        with self.assertRaisesRegex(ValueError,'Ink'):
            c.ink(c.ROOT/'remain/trial','remain',wrong)
        with self.assertRaisesRegex(ValueError,'Wrong watch layer'):
            c.verify(image=self.base)

    def test_recordings(self):
        self.assertEqual(c.verify(),dict(pairs=6,ticks=188100,panels=115,marks=297))
        self.assertEqual(c.probes(),dict(selectors=3072,cursors=74184,marks=4604))
        self.assertEqual(c.gallery(),(u.ROOT/'index.html').read_text())
