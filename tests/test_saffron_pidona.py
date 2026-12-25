from unittest import TestCase
from unittest.mock import patch

from tools import saffron_pidona as p


class PidonaReception(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=p.parent()
        cls.trial=p.build(cls.base,timed=True)
        cls.info=p.event(cls.base,timed=True)

    def test_parent_and_cues(self):
        self.assertEqual(p.r.sha(self.trial),p.TIMED)
        self.assertEqual(p.r.sha(p.build(self.base)),p.SHA)
        self.assertEqual(self.info['events'],{0x4c9:(0x5325b0,0x532783)})
        self.assertEqual(self.info['names'],[0x53263e,0x532709,0x532642,0x532646,0x532648])
        self.assertEqual(self.info['pauses'],[0x53265a,0x5326ab,0x532745,0x53277a])
        for addr in self.info['pauses']:
            self.assertEqual(self.trial[addr],0x2c)
        for addr in self.info['names']:
            self.assertEqual(self.trial[addr-2:addr],bytes.fromhex('4a03'))
        self.assertEqual(self.trial[0x532746:0x532753],bytes.fromhex('4e0150410019f345000104cc24'))
        self.assertEqual(len(set(self.info['marks'])),46)
        for begin,end in ((0x5335c0,0x533700),(0x5e4200,0x5e4700),(0x5d1ca0,0x5d1cb0),
                          (0x3b46f1,0x3b4804),(0x536078,0x536200)):
            self.assertEqual(self.base[begin:end],self.trial[begin:end])
        with self.assertRaisesRegex(ValueError,'base'):
            p.build(self.trial,timed=True)

    def test_unexpected_data(self):
        for k in (p.CODE,p.START,p.BITS,p.SLOT,0x5d1cb0,0x3b475a):
            mutated=bytearray(self.base)
            mutated[k]^=1
            with self.subTest(address=k),self.assertRaisesRegex(ValueError,'Changed'):
                p.guard(mutated)
        data=bytearray(self.base)
        data[0x8100:0x8104]=bytes.fromhex('22b02553')
        with self.assertRaisesRegex(ValueError,'reference'):
            p.guard(data)
        data=bytearray(self.base)
        table=p.g.f.TABLE
        data[table:table+5]=p.castle.slot_data(p.START-3,p.START+1)
        with self.assertRaisesRegex(ValueError,'Overlapping'):
            p.guard(data)

    def test_steam_words(self):
        source=p.t.source()
        for line in p.PAGES:
            with self.subTest(line=line),patch.object(p.t,'source',return_value={**source,line:source[line]+'X'}):
                with self.assertRaisesRegex(ValueError,'Steam'):
                    p.event(self.base,timed=True)

    def test_combined_hooks(self):
        from tools import saffron as s
        base=s.link(s.welcome('A'),s.victory.compile_event(s.a.read(),paired=True))
        joined=p.joined(base,timed=True)
        self.assertEqual(p.r.sha(joined),'a2323391c57e500db5f76d2eee7889aa09820a613e1945af11807de21a2269ed')
        self.assertEqual(base[0x5e4200:0x5e4700],joined[0x5e4200:0x5e4700])
        with self.assertRaisesRegex(ValueError,'Saffron chain'):
            p.joined(self.base,timed=True)

    def test_power_on_and_assisted(self):
        self.assertEqual(p.verify(),dict(frames=137415,samples=18065,gaps=6,solo=122974,alternate=123004))

    def test_pedestrians(self):
        self.assertEqual(p.verify_movement(),14318)

    def test_markers(self):
        self.assertEqual(p.verify_probes(timed=True),dict(slots=3072,samples=229379,bank53=3102,bank55=391))
