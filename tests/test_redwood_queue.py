from unittest import TestCase
from tools import redwood_queue as q


class BusyQueue(TestCase):
    def test_conditional(self):
        base=(q.s.ROOT/'test.sfc').read_bytes()
        trial=q.apply(base)
        self.assertEqual(q.r.sha(trial),q.SHA)
        with self.assertRaises(ValueError):
            q.apply(trial)
        self.assertEqual(base[0x5da240:0x5da280],trial[0x5da240:0x5da280])

    def test_forced_and_normal(self):
        results=q.verify()
        self.assertEqual(results['busy/equipment']['unblank'],'15 260 1334')
        self.assertEqual(results['busy/direct']['unblank'],'15 260 1328')
        self.assertEqual(results['normal/equipment']['refresh_frame'],1652)
