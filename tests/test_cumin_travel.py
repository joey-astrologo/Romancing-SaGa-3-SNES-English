import json
import unittest
from tools import cumin_travel_check as study

t=study.t


class Travel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.parent()

    def test_shared_speakers(self):
        info=t.event(self.base)
        cart=t.build(self.base)
        self.assertEqual(t.r.sha(cart),study.SHA)
        self.assertEqual(info['events'],{0x490:(0x53dff0,0x53e0c3),0x492:(0x53e0c4,0x53e1ba)})
        self.assertEqual(len(info['marks']),75)
        self.assertEqual([p[1]for p in info['calls'].values()],[0,3,4,5,0,1,4,5])
        for k,(start,end)in info['events'].items():
            self.assertEqual(cart[end-2:end+1],t.h('2c2400'))
            self.assertEqual({info['pauses'][k,i]for i in range(8)},{end-2})
            for i,voice in enumerate(t.LINES[k]):
                p=start+5*i
                self.assertEqual(cart[p:p+4],bytes([0x33,0xa9,17*voice,0x4e]))
                target=p+5+cart[p+4]
                self.assertLess(target,end-2)
                self.assertIn(target,info['paths'][k,voice]+[pc-2 for pc,(key,id_,_)in info['calls'].items()
                                                            if (key,id_)==(k,voice)])
        self.assertEqual(cart[0x3b2354:0x3b33d3],self.base[0x3b2354:0x3b33d3])
        self.assertEqual(cart[0x3cd9cd:0x3cd9eb],self.base[0x3cd9cd:0x3cd9eb])

    def test_collisions(self):
        for p in (t.START,t.BIT,0x6a3900,0x6a8700,0x5dc018,0x6a2530,0x6a2612,0x6a2700,0x67a50a,
                  0x3b3381,0x3b33af,0x3cd9cd,0x3d1dc0,0x3d14a0,*[t.c.home.slot(n)for n in t.NATIVE]):
            changed=bytearray(self.base)
            changed[p]^=1
            with self.subTest(address=hex(p)),self.assertRaises(ValueError):
                t.build(changed)

    def test_visits(self):
        data=study.verify()
        self.assertEqual(data,json.loads((study.ROOT/'results.json').read_text()))
        self.assertEqual((len(data['voices']),len(data['choices']),data['english'],data['pictures']),(80,34,106,1740))
        self.assertEqual(data['cpu'],dict(prior=3094,identical=3051,earlier_hits=11,hits=8,rejected=68))
        self.assertEqual(len({(x['role'],x['event'])for x in data['voices']if x['translated']}),8)
        self.assertEqual(sum(x['scroll']==2 for x in data['choices']+data['voices']),24)
        self.assertEqual(sum(x['option']for x in data['choices']),12)
        self.assertEqual(study.gallery(data),(study.ROOT/'index.html').read_text())
        with self.assertRaisesRegex(ValueError,'Different travel lettering'):
            study.lettering(study.v.pixels(study.ROOT/'voices/trial/tom/Sarah/150/stock/page2.png'),t.LINES[0x490][5])
