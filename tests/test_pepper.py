import json
import unittest
from tools import pepper_check as study

p=study.p


class Pepper(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=p.parent()

    def test_script_and_table(self):
        cart=p.build(self.base)
        self.assertEqual(p.r.sha(cart),study.SHA)
        self.assertEqual(p.event(self.base)['events'],{0x478:(0x53e710,0x53e91d),0x479:(0x53e91e,0x53e990),
                                                    0x47a:(0x53e991,0x53e9fb)})
        self.assertEqual(cart[0x67a21c:0x67a220],p.h('bf009869'))
        self.assertEqual(cart[p.BIT:p.BIT+0x560],self.base[0x67a600:0x67ab60])
        self.assertEqual(cart[0x67a600:0x67aca0],self.base[0x67a600:0x67aca0])
        self.assertEqual(cart[0x3b2903:0x3b33d3],self.base[0x3b2903:0x3b33d3])
        self.assertEqual(cart[0x53e83e:0x53e846],p.h('312a2a300479047a'))
        self.assertEqual(cart[0x53e871:0x53e877],p.h('2c04932526')+bytes([0x50]))
        self.assertEqual(cart[0x53e89f:0x53e8a8],self.base[0x3b2996:0x3b299f])
        self.assertEqual(cart[0x53e90c:0x53e91d],self.base[0x3b29ac:0x3b29bd])

    def test_guards(self):
        for addr in (0x67a21d,0x67a50a,0x67a600,0x3d1c58,p.BIT,p.START,*[v[0]for v in p.NATIVE.values()],
                     *[p.c.t.c.home.slot(n)for n in p.NATIVE]):
            bad=bytearray(self.base)
            bad[addr]^=1
            with self.subTest(address=hex(addr)),self.assertRaises(ValueError):
                p.build(bad)

    def test_visits(self):
        data=study.verify()
        self.assertEqual(data,json.loads((study.ROOT/'results.json').read_text()))
        self.assertEqual(study.gallery(data),(study.ROOT/'index.html').read_text())
        self.assertEqual((len(data['cases']),data['pictures'],data['windows'],data['frames'],data['sarah']),
                         (72,1536,1128,159318,18))
        self.assertEqual(len({(x['key'],x['first'],x['choice'],x['gap'])for x in data['cases']}),24)
        root=study.ROOT/'trial/493'
        a,b=[study.k.v.pixels(root/n/'150/10/page6.png')for n in ('stock','Julian')]
        self.assertEqual(a.tobytes(),b.tobytes())
        with self.assertRaisesRegex(ValueError,'Different ink'):
            study.k.lettering(a,32,39,study.lines(49639)[:2]+('Julian',))
