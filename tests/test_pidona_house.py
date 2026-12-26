import json
import sqlite3
import unittest
from contextlib import closing
from tools import pidona_house_check as c,field_progress,redbud

u,o,q=c.u,c.o,c.o.q


class ClaudiusHouse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=o.parent()
        cls.info=o.event(cls.base)
        cls.cart=o.build(cls.base)

    def test_sources(self):
        prior=field_progress.Coverage.from_tracker(json.loads((o.r.WORK/'story-map/cumin/records.json').read_text()))
        self.assertFalse(set(self.info['events'])&prior.scripts)
        self.assertFalse(set(o.SOURCES)&prior.records)
        self.assertEqual(set(o.SOURCES),{n for k in u.ALL for n,*_ in c.screens(k).values()}|{65356,65358})
        with closing(sqlite3.connect((o.r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
            for n,raw in db.execute('select line,en_cells from messages where line between 65321 and 65509'):
                text=' '.join(' '.join(x for x in json.loads(raw)if not x.startswith('*')).split())
                self.assertEqual(' '.join(row for page in self.info['pages'][n]for row in page),text,n)
        pages=self.info['pages']
        self.assertEqual(pages[65321],pages[65487])
        self.assertEqual(pages[65321][1],('He wishes to see you.',))
        self.assertEqual((len(pages[65379]),len(pages[65433])),(5,6))
        self.assertEqual(len(o.SOURCES),11)

    def test_events(self):
        self.assertEqual(o.r.sha(self.cart),u.SHA)
        self.assertEqual(q.validate_layer(q.p.read(),self.base,self.info),2515)
        self.assertEqual(self.info['events'][0x529],(0x4dbbff,0x4dc2d0))
        self.assertEqual(set(self.info['events']),set(range(0x527,0x52d)))
        self.assertEqual(len(self.info['pauses']),16)
        self.assertEqual(self.cart[0x3b636b:0x3b670d],self.base[0x3b636b:0x3b670d])
        self.assertEqual(self.cart[0x4dbbff:0x4dc2d0].count(o.FLASH),1)
        self.assertEqual(self.cart[0x4db9d0:0x4dc3a3].count(o.h('4a03')),0)
        self.assertIn(o.h('272a2a4f1d3005294d4d4f40'),self.cart[0x4dba63:0x4dbbfe])
        for n,(start,end)in self.info['events'].items():
            self.assertEqual(o.f.event_direct.SLOT.unpack_from(self.cart,o.f.slot(n)),(start%65536,0x4d,end%65536))
        bits=[i for i in range(o.START,o.STOP)if self.cart[q.TABLE+(i-q.FIRST)//8]&(1<<(i&7))]
        self.assertEqual(bits,self.info['marks'])

    def test_negative(self):
        for pos in (o.START,0x3b6585,q.HOOK,0x51ad5a,o.f.slot(0x529)):
            bad=bytearray(self.base)
            bad[pos]^=1
            with self.subTest(pos=hex(pos)),self.assertRaisesRegex(ValueError,'Expected Rosehip'):
                o.event(bad)
        with self.assertRaisesRegex(ValueError,'Expected Redbud'):
            o.rebase(self.cart)
        with self.assertRaisesRegex(ValueError,'Wrong ink'):
            c.ink(c.ROOT/'decline/trial','history',self.info)
        # Replacing the translated menu by a different selection must fail at the actual choice.
        with self.assertRaisesRegex(ValueError,'t29881'):
            c.ink(c.ROOT/'history/trial','decline',self.info)

    def test_presses(self):
        self.assertNotIn('relative',u.FLAGS)
        for en in (True,False):
            _,walk,_=u.inputs('relative',en)
            for k in u.FLAGS:
                lo,keys,shots=u.inputs(k,en)
                self.assertEqual(lo,u.LO)
                self.assertEqual(keys[:lo],walk[:lo])
                self.assertLess(lo,min(shots))
            _,tape,_=u.inputs('history',en)
            self.assertEqual([i for i in range(30500,34399)if tape[i]==8 and tape[i-1]!=8],
                             [30551,30860]if en else[30551,30700,30860])
            self.assertEqual(set(tape[30863:34400]),{255})

    def test_pair(self):
        self.assertEqual(c.verify(),dict(pairs=7,ticks=39258,panels=28,video=3108,marks=497))
        self.assertEqual(c.gallery(),(c.ROOT/'index.html').read_text())
        marks=[*o.order.event(o.order.parent())['marks'],*self.info['marks']]
        self.assertEqual(c.quince_check.probes(c.ROOT/'bank',u.SHA,marks),74184)

    def test_redbud(self):
        root=o.ROOT/'redbud'
        self.assertEqual(c.rebased(root),dict(pairs=7,ticks=39258,panels=28,video=3108,marks=497))
        self.assertEqual(c.gallery(root,'Redbud'),(root/'index.html').read_text())
        trial=(root/'test.sfc').read_bytes()
        marks=redbud.verify_markers(trial,[*redbud.fields(),self.info])
        self.assertEqual(len(marks),1828)
        self.assertEqual(c.quince_check.probes(root/'bank',o.r.sha(trial),marks),74184)
