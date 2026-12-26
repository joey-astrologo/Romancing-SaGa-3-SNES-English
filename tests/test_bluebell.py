import json
import re
import unittest
from tools import bluebell as b, bluebell_stage as stage, bluebell_report as report


class Bluebell(unittest.TestCase):
    def test_proof(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_gallery(self):
        for root,page in [(b.ROOT,report.render()),(b.FINAL/'battle',stage.combat.gallery(b.FINAL/'battle'))]:
            self.assertEqual((root/'index.html').read_text(),page)
            for link in re.findall(r'(?:src|href)="([^"]+)"',page):
                if not link.startswith('#'):
                    self.assertTrue((root/link.split('#')[0]).is_file(),link)

    def test_back_to_back_gates(self):
        cart=b.read()
        prior=b.c.read()
        self.assertEqual(cart[0x6b0967:0x6b096b],bytes.fromhex('5c300a6b'))
        self.assertEqual(cart[0x6b0a87:0x6b0a8b],bytes.fromhex('5c8c1cc0'))
        self.assertEqual(cart[0x6b0900:0x6b0967],prior[0x6b0900:0x6b0967])
        diff={n for n in range(3072)if cart[0x410000+n*5:0x410005+n*5]!=prior[0x410000+n*5:0x410005+n*5]}
        self.assertEqual(diff,{0x454,0x455,0x456})
        self.assertEqual(set(b.j.gate.native_calls(cart))-set(b.j.gate.native_calls(prior)),
                         set(b.door.GATES.values()))
