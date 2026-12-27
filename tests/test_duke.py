import unittest
from tools import duke as u,duke_check as t


class Tournament(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_tournament(self):
        self.assertEqual(u.r.sha(self.cart),t.SHA)
        data=t.verify(self.cart)
        self.assertEqual((data['records'],data['screens'],data['blocks'],data['pixels']),(11,14,205,16202))
        self.assertEqual(data['draws'][0][0],data['draws'][1][2])
        self.assertEqual(data['samples']['award']['finish'],[1925,1961])

    def test_control_bytes(self):
        cart=bytearray(self.cart)
        for pc in (0x3b9799,0x3b984d,0x3b9897,0x3b98b4,0x3b9933,0x5c240,0x5f66a):
            with self.subTest(pc=hex(pc)):
                cart[pc]^=1
                with self.assertRaisesRegex(Exception,'registration|sampler'):
                    t.native(self.before,cart)
                cart[pc]^=1

    def test_source_spans(self):
        entries,forms=u.town.archive()
        _,runs=u.town.split(entries[0x5cc],forms)
        for n,ops in enumerate((runs[0],*runs[-4:])):
            k=0x7ac if not n else 0x7ae+n
            a,b=u.SITES[k]
            self.assertEqual(self.before[a:b],b''.join(op.encode() for op in ops))
        self.assertEqual(u.SITES[0x7ad],(u.gate.START+23,u.gate.TAIL))
