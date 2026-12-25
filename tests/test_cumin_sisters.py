import json
import unittest
from tools import cumin_sisters_check as study

s=study.s


class Sisters(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=s.parent()

    def test_scripts_and_return(self):
        info=s.event(self.base)
        self.assertEqual(info['events'],{0x48a:(0x53d890,0x53dab0),0x48b:(0x53dab1,0x53dacd),
                                         0x48d:(0x53dc30,0x53dd93),0x48e:(0x53dace,0x53db95)})
        self.assertEqual(len(info['marks']),169)
        self.assertEqual(list(info['calls'].values()),[s.h(x)for x in ('8ca8','8d9aae','85abae')])
        image=s.build(self.base)
        self.assertEqual(s.r.sha(image),study.SHA)
        self.assertEqual(image[0x53dc20:0x53dc30],self.base[0x53dc20:0x53dc30])
        self.assertEqual(image[0x3b3113:0x3b33af],self.base[0x3b3113:0x3b33af])
        self.assertEqual(image[0x53db3d:0x53db95],self.base[0x3b32ee:0x3b3346])
        self.assertEqual(image[s.c.home.slot(0x48f):s.c.home.slot(0x48f)+5],bytes(5))

    def test_stale_parent(self):
        for pos in (s.START,s.BIT,0x53dc30,0x67aa64,0x6a3640,0x6a33a9,0x6a2612,0x67a50a,
                    0x3d1488,0x3d1490,0x3d1e24,*[s.c.home.slot(k)for k in s.NATIVE],*[a for a,_ in s.NATIVE.values()]):
            bad=bytearray(self.base)
            bad[pos]^=1
            with self.subTest(address=hex(pos)),self.assertRaises(ValueError):
                s.build(bad)

    def test_routes_and_names(self):
        report=study.verify()
        self.assertEqual(report,json.loads((study.ROOT/'results.json').read_text()))
        self.assertEqual(report['cpu'],dict(prior=6195,identical=6182,hits=3,rejected=17))
        self.assertEqual({x['end']for x in report['cases']},{80591,81116,80670,81270})
        self.assertEqual(study.gallery(report),(study.ROOT/'index.html').read_text())
        with self.assertRaisesRegex(ValueError,'Different lettering'):
            study.ink(study.ROOT/'trial/Sarah/ordinary/150/W',None,'Sarah','I','ordinary')
