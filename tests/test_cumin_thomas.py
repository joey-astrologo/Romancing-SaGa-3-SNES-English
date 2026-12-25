import json
import unittest
from tools import cumin_thomas_check as check

t,c=check.t,check.c


class Thomas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=c.read()

    def test_exact_steam_and_controls(self):
        info=t.event(self.base)
        self.assertEqual(info['events'],{0x489:(0x53d700,0x53d882)})
        self.assertEqual(len(info['marks']),71)
        self.assertEqual(len(info['waits']),5)
        self.assertEqual(list(info['calls'].values()),[t.h('e0d996'),t.h('95e5a08e')])
        image=t.build(self.base)
        self.assertEqual(t.r.sha(image),check.SHA)
        self.assertEqual(image[t.START:t.START+3],self.base[0x3b3129:0x3b312c])
        self.assertEqual(image[0x53d86e:0x53d882],self.base[0x3b3182:0x3b3196])
        self.assertEqual(image[0x3b3113:0x3b33af],self.base[0x3b3113:0x3b33af])

    def test_rejects_stale_slots_and_storage(self):
        for position in (t.START,t.SLOT,0x6a3380,t.BIT,0x6a259c,0x6a2612,0x67a50a,0x3b312f,0x3d1498):
            bad=bytearray(self.base)
            bad[position]^=1
            with self.subTest(address=hex(position)),self.assertRaises(ValueError):
                t.build(bad)

    def test_edited_names(self):
        report=check.verify()
        self.assertEqual(report,json.loads((check.ROOT/'results.json').read_text()))
        self.assertEqual(report['cpu'],dict(existing=6181,identical=6178,new=2,rejected=12))
        self.assertEqual((report['windows'],report['pictures']),(176,224))
        self.assertEqual({case['end']for case in report['cases']},{80724,81249})
        self.assertEqual(check.gallery(report),(check.ROOT/'index.html').read_text())
        with self.assertRaisesRegex(ValueError,'Different lettering'):
            check.window(check.v.pixels(check.ROOT/'trial/150/W/page5.png'),32,39,('W..',))
