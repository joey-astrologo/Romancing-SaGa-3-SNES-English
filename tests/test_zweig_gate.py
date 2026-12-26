import unittest
from tools import zweig_gate_check as v


class Gate(unittest.TestCase):
    def test_visits(self):
        self.assertEqual(v.verify(),dict(pairs=8,ticks=36624,marks=134,panels=8))
        self.assertEqual((v.ROOT/'index.html').read_text(),v.gallery())

    def test_bounds(self):
        t=v.t
        cart=t.parent.read()
        trial=t.build(cart)
        layer=t.event(cart)
        self.assertEqual(set(layer['events']),{0x5cf,0x5d2})
        for n,(start,stop)in layer['events'].items():
            self.assertEqual(t.f.event_direct.SLOT.unpack_from(trial,t.f.slot(n)),(start&65535,0x75,stop&65535))
            self.assertEqual(trial[stop],0)
        self.assertEqual(layer['waits'][82703][-1],layer['events'][0x5cf][1])
        self.assertEqual(trial[t.START:t.END],cart[t.START:t.END])
        self.assertEqual(trial[t.f.slot(0x5cc):t.f.slot(0x5cc)+5],bytes(5))
        self.assertEqual(trial[0x5c240:0x5f69c],cart[0x5c240:0x5f69c])
