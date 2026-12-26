import json
import re
import unittest
from tools import lavatera as u, lavatera_report as report, lavatera_stage as stage, primula_names


class Lavatera(unittest.TestCase):
    def test_replay(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_scope(self):
        base,image=u.n.read(),u.read()
        fmt=u.a.f.slot
        self.assertEqual({k for k in range(3072)if image[fmt(k):fmt(k)+5]!=base[fmt(k):fmt(k)+5]},
                         {0x553,*range(0x459,0x465)})
        primula_names.check_installed(image)
        for addr in (0x6b0b1c,0x6b0f00,0x6b0f80):
            with self.subTest(address=addr),self.assertRaises(ValueError):
                bad=bytearray(image)
                bad[addr]^=1
                primula_names.check_installed(bad)

    def test_report(self):
        page=report.render()
        self.assertEqual(page,(u.ROOT/'index.html').read_text())
        self.assertEqual(page.count('<img '),50)
        for url in re.findall(r'(?:href|src)="([^"]+)"',page):
            if url.startswith('#'):
                self.assertIn(f'id="{url[1:]}"',page)
            else:
                self.assertTrue((u.ROOT/url).is_file(),url)
