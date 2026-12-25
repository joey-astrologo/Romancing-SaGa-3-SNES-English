"""Verify both doorman branches and preserve the early exit for Thomas."""
from copy import deepcopy
import json
from pathlib import Path
import re
import unittest
from tools import pidona_home as h,pidona_home_check as proof


class PidonaHome(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=h.v.read()
        cls.cart=h.build(cls.base)
        cls.report=json.loads((proof.ROOT/'results.json').read_text())

    def test_source_and_caller(self):
        self.assertEqual(tuple(h.source(self.base)),(65659,65686,65700))
        self.assertEqual(self.cart[0x3b68d1:0x3b68e2],self.base[0x3b68d1:0x3b68e2])
        self.assertEqual(self.cart[0x3b68e2:0x3b68e4],h.h('4f5c'))
        self.assertEqual(self.cart[0x3b68e4:0x3b6947],self.base[0x3b68e4:0x3b6947])
        self.assertEqual(self.cart[h.slot(0x532):h.slot(0x533)],bytes(5))
        self.assertEqual(self.cart[0x5d1a70:0x5d1d40],self.base[0x5d1a70:0x5d1d40])
        self.assertEqual(self.cart[0x67967f:0x679684],h.h('89bfb8d0ac'))
        self.assertEqual(h.r.sha(self.cart),proof.SHA)

    def test_script(self):
        info=h.event(self.base)
        self.assertEqual(info['events'],{0x532:(0x53425b,0x534340),0x533:(0x5343a9,0x534400)})
        self.assertEqual(len(set(info['marks'])),50)
        self.assertEqual(len(set(info['names'])),12)
        for pc in info['names']:
            self.assertEqual(self.cart[pc-2:pc],h.h('4a03'))
        for pc in info['waits']:
            self.assertEqual(self.cart[pc],0x2c)

    def test_conflicts(self):
        for p in (0x3b68e2,h.slot(0x532),h.slot(0x533),0x53425b,0x540842,0x5d1aa1,0x679630,
                  0x5d1a22,0x5d30c8,0x53ca3f,0x6b0460,0x6b0600,0x6b0800,0x3d1498):
            cart=bytearray(self.base)
            cart[p]^=1
            with self.subTest(offset=hex(p)),self.assertRaises(ValueError):
                h.build(cart)

    def test_recordings(self):
        self.assertEqual(proof.verify(),self.report)

    def test_missing_checks(self):
        for key,item in [('cpu','earlier'),('cpu','rejected'),('cpu','new'),('doors','windows'),
                         ('doors','presses'),('routes','thomas'),('routes','quest_pictures')]:
            changed=deepcopy(self.report)
            changed[key][item]-=1
            with self.subTest(key=key,item=item),self.assertRaises(ValueError):
                proof.gallery(changed)
        for key in ('switches','markers'):
            with self.assertRaises(ValueError):
                proof.gallery(dict(self.report,**{key:0}))

    def test_links(self):
        html=(proof.ROOT/'index.html').read_text()
        self.assertEqual(html.count('<img '),20)
        for link in re.findall(r'(?:src|href)="([^"]+)"',html):
            if link.startswith('#'):
                self.assertIn('id="'+link[1:]+'"',html)
            else:
                self.assertTrue((proof.ROOT/link).is_file(),link)
