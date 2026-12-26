import unittest
from unittest.mock import patch

from tools import event_rebuild,hibiscus_advisors as h,hibiscus_advisors_check as proof


class GovernmentAdvisors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=h.primrose.read()
        cls.data=h.event(cls.base)
        cls.cart=h.build(cls.base)

    def test_sources_and_callers(self):
        self.assertEqual(h.r.sha(self.cart),h.SHA)
        self.assertEqual(len(h.RECORDS),11)
        self.assertEqual(len(set(self.data['marks'])),189)
        callers=[(entry['id'],code,args[0]) for entry in event_rebuild.extract(h.r.rom_bytes(),extended=True)
                 for code,args,_ in entry.get('ops',())if code in (-1,-2)and args[0]in h.NATIVE]
        self.assertEqual(callers,[('90B',-2,0x954),('937',-1,0x938),('955',-1,0x956),
                                  ('955',-1,0x957),('955',-1,0x958)])
        self.assertEqual(h.batch.width(h.PAGES[54773][0][0]),80)
        with patch.dict(h.LABELS,{55689:'Send reinforcements!'}):
            with self.assertRaisesRegex(ValueError,'Incorrect words'):
                h.source(self.base)

    def test_unchanged_commands(self):
        for n,(lo,hi)in h.NATIVE.items():
            start,end=self.data['events'][n]
            self.assertEqual(self.base[lo:hi],self.cart[lo:hi])
            self.assertEqual(self.cart[end],0)
            self.assertEqual(h.g.engine.event_direct.SLOT.unpack_from(self.cart,h.g.home.slot(n)),
                             (start&65535,0x55,end&65535))
            first,last=h.LINES[n][0],h.LINES[n][-1]
            prior=self.base[lo:0x3c0000+h.POSITIONS[first][0]]
            suffix=self.base[0x3c0000+h.POSITIONS[last][1]:hi]
            self.assertEqual(self.cart[start:start+len(prior)],prior)
            self.assertEqual(self.cart[end-len(suffix):end],suffix)
            if n>=0x956:
                self.assertIn(h.h('2c4d282526'),self.cart[start:end])
                self.assertEqual(self.cart[start:start+16],h.h('480104102700004f324e022e2e2a0961'))
                self.assertIn(h.h('480104102700004f3c4f1e7801'),suffix)

    def test_guards(self):
        for at in (0x55f058,0x55f570,0x6ca6eb,0x6ca78e,0x67a21b,0x3c6b40,0x3c6b5c,h.g.home.slot(0x938)):
            trial=bytearray(self.base)
            trial[at]^=1
            with patch.object(h,'PARENT',h.r.sha(trial)):
                with self.assertRaises(ValueError):
                    h.guard(trial)
        shot=proof.pixel(proof.ROOT/'trial/drills_ready0/t137370.png')
        with self.assertRaisesRegex(ValueError,'Missing'):
            proof.scene(shot,'drills',137620,8)

    def test_controls_and_outcomes(self):
        result=proof.verify()
        self.assertEqual((len(result['main']),result['frames'],result['screens']),(13,24600,79))
        self.assertEqual((result['minimums'],len(result['presses'])),(9,32))
        self.assertEqual(result['help'],dict(routes=22,frames=38760,screens=116))
        self.assertEqual(sum(case['amount']==40000 for case in result['main']),3)
        self.assertEqual(sum(case['amount']==50000 for case in result['main']),6)
