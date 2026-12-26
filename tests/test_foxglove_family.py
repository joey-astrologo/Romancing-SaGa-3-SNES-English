"""House Rzhyev source, pool, glyph, controller and bitmap checks."""
import json
import unittest
from unittest.mock import patch

from tools import foxglove_family_check as q

t, u = q.t, q.u


class House(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = t.parent.read()
        cls.info = t.event(cls.base)
        cls.cart = t.build(cls.base)

    def test_allocation(self):
        self.assertEqual(t.r.sha(self.cart), u.SHA)
        self.assertEqual(self.info['events'], {
            0x709: (0x7563c0, 0x756444), 0x70a: (0x756445, 0x7564c0),
            0x70b: (0x7564c1, 0x75656c), 0x70c: (0x756d00, 0x756e88)})
        self.assertEqual([(a, len(d)) for a, d in self.info['edits'] if len(d) != 5],
                         [(0x7563c0, 429), (0x74b8c8, 54), (0x756d00, 393), (0x74b9f0, 50)])
        expected = set(self.info['marks'])
        self.assertEqual(len(expected), 171)
        for first, stop, _ in t.REGIONS:
            for pc in range(first, stop):
                at = t.p.LOW + (pc-0x750000)//8
                self.assertEqual(bool(self.cart[at] & (1 << (pc%8))), pc in expected)
        for n, (a, b) in self.info['events'].items():
            self.assertEqual(t.f.event_direct.SLOT.unpack_from(self.cart, t.f.slot(n)),
                             (a & 65535, 0x75, b & 65535))
        with self.assertRaisesRegex(ValueError, 'Expected Lily'):
            t.event(self.cart)

    def test_both_sources(self):
        self.assertEqual(t.LINES, {0x709: 46724, 0x70a: 46731, 0x70b: 46740, 0x70c: 46749})
        for addr in (*t.ACTORS.values(), 0x3be88c, 0x3be8ac, 0x3be8d2, 0x3be8fb):
            changed = bytearray(self.base)
            changed[addr] ^= 1
            with self.assertRaises(ValueError):
                t.source(changed)
        with patch.dict(t.PAGES, {46749: t.PAGES[46749][:2]}):
            with self.assertRaisesRegex(ValueError, 'Changed Steam speech 46749'):
                t.source(self.base)

    def test_pages(self):
        for n, line in t.LINES.items():
            for page in t.PAGES[line]:
                self.assertLessEqual(len(page), 4)
                self.assertLessEqual(max(map(t.f.batch.width, page)), 208)
            lo, before, _ = u.inputs(f'{n:03X}', False)
            _, after, _ = u.inputs(f'{n:03X}', True)
            self.assertEqual(before[:lo], u.WALK[:lo])
            self.assertEqual(len(before), len(after))
            diff = [i for i, (x, y) in enumerate(zip(before, after)) if x != y]
            self.assertEqual(diff, [30780, 30781, 30782, 30998, 30999, 31000] if n == 0x70c else [])
            for pc in self.info['waits'][n][:-1]:
                self.assertEqual(self.cart[pc:pc+3], bytes.fromhex('2c4f40'))
            self.assertEqual(self.info['waits'][n][-1], self.info['events'][n][1])

    def test_controller(self):
        proof = q.verify()
        self.assertEqual(proof, dict(pairs=5, ticks=33436, panels=6, marks=171, scripts=4, records=4))
        self.assertEqual(proof, json.loads((q.ROOT / 'results.json').read_text())['proof'])
        self.assertEqual(q.gallery(), (q.ROOT / 'index.html').read_text())

    def test_cpu(self):
        reader = q.probes()
        self.assertEqual(reader, dict(selectors=3072, probes=74184, hits=6620))
        self.assertEqual(reader, json.loads((q.ROOT / 'results.json').read_text())['reader'])
