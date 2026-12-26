import json
import sqlite3
import unittest
from contextlib import closing
from tools import pidona_order_check as c, rosehip

u,o,q=c.u,c.o,c.o.q


class PidonaOrder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=o.parent()
        cls.info=o.event(cls.base)
        cls.cart=o.build(cls.base)

    def test_source(self):
        with closing(sqlite3.connect((o.r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
            rows={line:json.loads(en)for line,en in db.execute(
                'SELECT line,en_cells FROM messages WHERE line BETWEEN 64377 AND 64810')}
        self.assertEqual(rows.pop(64623),[';*pause'])
        self.assertEqual(set(rows),set(o.SOURCES))
        self.assertEqual(len(rows),26)
        def join(page):
            return ' '.join(line for screen in page for line in screen)
        def words(cells):
            return ' '.join(' '.join(token for token in cells if token and not token.startswith('*')).split())
        for n,pages in self.info['pages'].items():
            text=rows[n]
            if n==64585:
                text=text[:text.index('*endmale')]
            self.assertEqual(join(pages),words(text),n)
        for (n,role),voice in self.info['voices'].items():
            tag=('julian','thomas','mikhail','khalid','sarah','ellen','catalina','monica')[role]
            if n==64772 and role<4:
                tag='male'
            if n==64491 and role>=4:
                tag='female'
            self.assertEqual(join(voice),words(rows[n][rows[n].index('*'+tag):rows[n].index('*end'+tag)]))
        self.assertEqual({target[0]for key in u.ALL for target in c.screens(key).values()}|set(o.MENU),
                         set(o.SOURCES))

    def test_slots(self):
        self.assertEqual(o.r.sha(self.cart),u.SHA)
        events=self.info['events']
        self.assertEqual(set(events),set(range(0x50b,0x51a))-{0x50c,0x511})
        for n,(start,stop)in events.items():
            self.assertEqual(o.f.event_direct.SLOT.unpack_from(self.cart,o.f.slot(n)),
                             (start&65535,0x4d,stop&65535))
            self.assertTrue(any(lo<=start<stop<hi and n in group for (lo,hi),group in o.GROUPS.items()))
        self.assertEqual(events[0x519][1],0x4d9a96)
        self.assertEqual(self.cart[0x426cee:0x426f82],self.base[0x426cee:0x426f82])
        self.assertEqual(self.cart[0x3b5c55:0x3b60fb],self.base[0x3b5c55:0x3b60fb])
        self.assertEqual(self.info['marks'],[n for n in range(q.FIRST,q.STOP)
                         if self.cart[q.TABLE+(n-q.FIRST)//8] & (1<<(n&7))])
        self.assertEqual(len(self.info['pauses']),19)

    def test_rebase(self):
        control=q.build(q.p.read())
        self.assertEqual(o.r.sha(control),o.CORRECTED)
        self.assertEqual(o.event(control)['edits'],self.info['edits'])
        self.assertEqual(o.r.sha(o.build(control)),
                         '2e4c1e8956933a38aa8194180ae3d410a9093185c426ff697493f32f725c2e1e')

    def test_negative(self):
        for at in (o.f.slot(0x510),o.f.slot(0x50d),0x3cd96f,0x426cee,0x4d5800,0x4d9a96,
                   0x3b5c55,0x3b60fa,q.TABLE,q.HOOK,q.READER):
            bad=bytearray(self.base)
            bad[at]^=1
            with self.subTest(at=hex(at)),self.assertRaisesRegex(ValueError,'Expected Quince'):
                o.build(bad)
        with self.assertRaisesRegex(ValueError,'mask'):
            c.ink(c.ROOT/'reply6/trial','reply7',self.info)
        with self.assertRaisesRegex(ValueError,'mask'):
            c.ink(c.ROOT/'nothing/trial','weapon',self.info)

    def test_tapes(self):
        self.assertEqual([k for k in u.ALL if not u.flags(k)],['cain','order','west','east'])
        for k in u.ALL:
            for en in (True,False):
                lo,data,shots,parent=u.inputs(k,en)
                self.assertTrue(lo<min(shots)<max(shots)<len(data))
                if lo:
                    self.assertEqual(data[:lo],u.inputs(parent,en)[1][:lo])
        self.assertEqual(u.inputs('order',True)[1],u.inputs('order',False)[1])
        self.assertEqual(u.inputs('east',True)[1],u.inputs('east',False)[1])

    def test_study(self):
        self.assertEqual(c.verify(),dict(routes=28,frames=131206,ink=155,marks=706,image_pairs=0))
        self.assertEqual(c.gallery(),(c.ROOT/'index.html').read_text())

    def test_joined(self):
        root=o.ROOT/'rose'
        self.assertEqual(c.joined(root,rosehip.read()),dict(routes=28,frames=131206,ink=155,marks=706,image_pairs=247))
        self.assertEqual(c.qc.probes(rosehip.FINAL/'bank',rosehip.SHA,self.info['marks']),74184)
        self.assertEqual(c.gallery(root,title='Rosehip'),(root/'index.html').read_text())
