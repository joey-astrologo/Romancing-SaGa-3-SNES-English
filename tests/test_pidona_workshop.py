import json
import unittest
from tools import pidona_workshop_check as c, field_progress

u,w=c.u,c.w


class Workshop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=w.parent()
        cls.info=w.event(cls.base)
        cls.cart=w.build(cls.base)

    def test_steam(self):
        ledger=json.loads((w.r.WORK/'story-map/cumin/records.json').read_text())
        prev=field_progress.Coverage.from_tracker(ledger)
        self.assertFalse(prev.scripts.intersection(w.NATIVE))
        self.assertFalse(prev.records.intersection(w.SOURCES))
        self.assertEqual(set(self.info['pages'])|set(w.ROLES),set(w.SOURCES))
        self.assertEqual(len(self.info['voices']),32)
        self.assertEqual(len(self.info['pages'][64003]),8)
        self.assertEqual(len(self.info['pages'][64080]),2)
        self.assertEqual(' '.join(self.info['pages'][64099][0]),"You'll end up just like he did! No way!")
        self.assertEqual(len(set(self.info['voices'][63939,i]for i in range(8))),5)
        self.assertEqual(set(w.SOURCES),{64124}|{row[0]for row in c.FRAMES.values()}|
                         set(c.SAILORS['black'])|set(c.SAILORS['herman']))

    def test_placement(self):
        self.assertEqual(w.r.sha(self.cart),u.SHA)
        self.assertEqual(self.info['events'],{0x505:(0x55bf78,0x55cc4a),0x506:(0x55b900,0x55bc29),
                                              0x507:(0x55d708,0x55d962),0x508:(0x55d968,0x55dbf2)})
        for n,(lo,hi)in self.info['events'].items():
            self.assertEqual(w.f.event_direct.SLOT.unpack_from(self.cart,w.f.slot(n)),(lo&65535,0x55,hi&65535))
        for at in w.ISLANDS:
            self.assertEqual(self.cart[at-8:at+9],self.base[at-8:at+9])
        k=w.k
        self.assertEqual(self.base[k.TABLE+1127:k.TABLE+k.LENGTH],self.cart[k.TABLE+1127:k.TABLE+k.LENGTH])
        self.assertEqual(sorted(self.info['marks']),[pc for pc in range(k.FIRST,0x55dc38)
                         if self.cart[k.TABLE+(pc-k.FIRST)//8] & (1<<(pc%8))])
        self.assertEqual(len(self.info['marks']),986)
        self.assertEqual(self.cart[0x3b567f:0x3b5c55],self.base[0x3b567f:0x3b5c55])

    def test_nora(self):
        self.assertEqual(self.info['names'],{63893:0x55bfcf,64120:0x55cc1c,64202:0x55bbfc})
        for n,at in self.info['names'].items():
            self.assertEqual(self.cart[at-2:at],b'\x4a\x19')
            line=w.NAMES[n][0]
            if n!=63893:
                start=w.f.batch.width(line.split('Nora')[0])
                xs={x for x,y in c.latin.compose(line,w.f.batch.FONT)[0]}
                self.assertIn(start,xs)
                self.assertEqual(start-max(x for x in xs if x<start)-1,5)
        self.assertEqual(c.verify_names(c.ROOT/'names',self.base,self.cart),30)

    def test_fail_closed(self):
        for address in (0x3b598e,0x3d1548,0x55600d,0x556070,w.k.TABLE,0x55dc39,0x55f162,0x67a21b,
                        *(w.f.slot(n)for n in w.NATIVE),*(p for a,b in w.REGIONS for p in (a,b-1,a-0x400000))):
            bad=bytearray(self.base)
            bad[address]^=1
            with self.subTest(pc=hex(address)),self.assertRaises(ValueError):
                w.guard(bad)
        bad=bytearray(self.base)
        bad[0x800:0x804]=w.h('af01bd55')
        with self.assertRaisesRegex(ValueError,'long operand'):
            w.guard(bad)
        bad=bytearray(self.base)
        w.f.event_direct.SLOT.pack_into(bad,w.f.slot(0x42),0xc100,0x55,0xc200)
        with self.assertRaisesRegex(ValueError,'high 55'):
            w.guard(bad)

    def test_coverage(self):
        self.assertEqual(c.verify(),dict(pairs=12,frames=141360,screens=97,marks=986,masks=30,records=29))
        self.assertEqual(c.gallery(),(c.ROOT/'index.html').read_text())
        with self.assertRaisesRegex(ValueError,'workshop ink'):
            c.ink(c.ROOT/'trial','voice7',29148,self.info)
        sample=(c.ROOT/'trial/field.tsv').read_text().splitlines()[32188].split()
        for i in (2,3,4,7,9,10,11,12):
            other=sample.copy()
            other[i]='changed'
            with self.assertRaises(ValueError):
                c.gameplay([sample],[other])


class AutomaticReply(unittest.TestCase):
    def test_automatic_timers(self):
        from tools import pidona_workshop_exit as out
        base=w.build(w.parent())
        fast=out.event(base,0x20)
        slow=out.event(base,0x70)
        self.assertEqual(fast['events'],{0x50a:(0x55bc38,0x55bcaa)})
        self.assertEqual(len(fast['marks']),19)
        self.assertEqual(fast['marks'],slow['marks'])
        self.assertEqual(fast['edits'][1:],slow['edits'][1:])
        body=fast['edits'][0][1]
        self.assertEqual(body[-24:],base[0x3b5c3d:0x3b5c55])
        self.assertEqual(slow['edits'][0][1],body[:-23]+b'\x70'+body[-22:])
        self.assertEqual(out.verify(),{'native':69,'quick':69,'read':229})
        self.assertEqual(out.gallery(),(out.ROOT/'index.html').read_text())
