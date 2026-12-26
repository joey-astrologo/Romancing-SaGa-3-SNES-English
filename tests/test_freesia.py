import json
import unittest
from tools import freesia_beats as b, field_progress

c,t,q=b.c,b.t,b.q


class Freesia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=q.parent()
        cls.info=q.event(cls.base)
        cls.trial=q.build(cls.base)

    def test_coverage(self):
        records=json.loads((q.r.WORK/'story-map/cumin/records.json').read_text())
        prior=field_progress.Coverage.from_tracker(records)
        self.assertEqual(prior.records.intersection(q.LINES),set(q.INHERITED))
        self.assertEqual(prior.scripts.intersection(q.NATIVE),{0x631})
        after=prior.extend((q.NATIVE,q.LINES))
        self.assertEqual(tuple(x-y for x,y in zip(after.totals(),prior.totals())),(36,6))
        self.assertEqual(self.info['pages'][37315],(('What a jerk...','He stole my thunder.'),))
        self.assertEqual(self.info['pages'][79439],(('Ahem! Right here, guys.',),))
        self.assertEqual(self.info['voices'][6],('I wonder what','his motives are.'))
        self.assertEqual(self.info['voices'][7],('Who are you','under that mask?'))
        self.assertEqual(len(self.info['pages'][79329]),4)
        self.assertEqual(len(self.info['pauses']),28)
        self.assertEqual(len(self.info['menus']),2)

    def test_install(self):
        self.assertEqual(q.r.sha(self.trial),t.SHA)
        info=self.info
        self.assertEqual(set(info['events']),set(q.NATIVE))
        for n,(lo,hi)in info['events'].items():
            self.assertEqual(q.event_direct.SLOT.unpack_from(self.trial,q.slot(n)),(lo&65535,0x42,hi&65535))
            self.assertTrue(any(a<=lo<hi<b for a,b,_ in q.REGIONS))
        marks=[i for lo,hi,_ in q.REGIONS for i in range(lo,hi)
               if self.trial[q.BIT+(i-0x420000)//8]&(1<<(i%8))]
        self.assertEqual(info['marks'],marks)
        self.assertEqual(len(set(marks)),582)
        self.assertTrue(all(0x50<=self.trial[k]<0x60 for k in marks))
        self.assertEqual(self.trial[0x4275bd:0x427797],self.base[0x4275bd:0x427797])
        for key,rows in info['pages'].items():
            for page in rows:
                self.assertLessEqual(len(page),4 if key in q.WIDE else 3)
                for line in page:
                    self.assertLessEqual(q.batch.width(line),208 if key in q.WIDE else 128)
        with self.assertRaisesRegex(ValueError,'Too long'):
            q.wrap('W'*60)

    def test_guard(self):
        for addr in [0x384e5a,0x3bb07c,0x3cd871,0x3cdadf,0x3cdce7,0x4275bd,
                     q.slot(0x631),q.slot(0xbc9),*(x for lo,hi,_ in q.REGIONS
                     for x in (lo,hi-1,lo-0x400000,q.BIT+(lo-0x420000)//8))]:
            bad=bytearray(self.base)
            bad[addr]^=1
            with self.subTest(address=hex(addr)),self.assertRaises(ValueError):
                q.guard(bad)
        bad=bytearray(self.base)
        q.event_direct.SLOT.pack_into(bad,q.slot(0x14),0x5492,0x42,0x54aa)
        with self.assertRaisesRegex(ValueError,'Event overlap'):
            q.guard(bad)
        bad=bytearray(self.base)
        bad[0x1000:0x1004]=q.h('22a05442')
        with self.assertRaisesRegex(ValueError,'Long reference'):
            q.guard(bad)

    def test_choice_failures(self):
        with self.assertRaisesRegex(ValueError,'Incorrect lettering'):
            c.ink(c.ROOT/'trial/t28420.png',self.info,7,28420)
        with self.assertRaisesRegex(ValueError,'Wrong selected answer'):
            c.ink(c.ROOT/'trial/t35950.png',self.info,6,35990)
        original=(c.ROOT/'trial/field.tsv').read_text().splitlines()[28608].split()
        for index in (2,4,7,8,9,10,11,12,14):
            wrong=original.copy()
            wrong[index]='?'
            with self.subTest(column=index),self.assertRaises(ValueError):
                c.gameplay([original],[wrong])

    def test_laughs(self):
        alt=b.adjust(self.trial)
        self.assertEqual(q.r.sha(alt),b.SHA)
        self.assertEqual(alt,q.build(self.base,compact=True))
        with self.assertRaisesRegex(ValueError,'Changed laughter spacing'):
            b.adjust(alt)
        self.assertEqual(b.verify(),4570)
        self.assertEqual(b.verify_edges(),18)
        self.assertEqual(b.verify_compact(),39700)
        self.assertEqual(b.gallery(),(b.ROOT/'index.html').read_text())

    def test_routes(self):
        report=c.verify(c.ROOT,self.base,self.trial)
        self.assertEqual(report['records'],q.LINES)
        self.assertEqual(report['marks'],582)
        self.assertEqual((report['pairs'],report['frames'],report['shots'],report['minimum']),(11,88600,60,100))
        self.assertEqual(c.gallery(),(c.ROOT/'index.html').read_text())


if __name__=='__main__':
    unittest.main()
