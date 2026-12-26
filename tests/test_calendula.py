import json
import re
import unittest
from tools import calendula as u, calendula_stage as stage, calendula_report as report


class Calendula(unittest.TestCase):
    def test_recordings(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_both_orders(self):
        parent=u.f.read()
        image=u.read()
        slot=u.f.a.f.slot
        self.assertEqual({k for k in range(3072)if image[slot(k):slot(k)+5]!=parent[slot(k):slot(k)+5]},
                         set(range(0xa71,0xa75)))
        start=0x6d5a00
        for offset in (3,10,17,36):
            pc=start+offset
            self.assertEqual(image[pc],0xd0)
            target=pc+2+int.from_bytes(image[pc+1:pc+2],'little',signed=True)
            self.assertEqual(image[target:target+4],bytes.fromhex('5c3f91d8'))
        with self.assertRaises(ValueError):
            u.d.compact(image)

    def test_gallery(self):
        page=report.render()
        self.assertEqual((u.ROOT/'index.html').read_text(),page)
        self.assertEqual(page.count('<img '),18)
        for folder in (u.ROOT,u.FINAL/'battle',u.FINAL/'orders'):
            text=(folder/'index.html').read_text()
            for url in re.findall(r'(?:href|src)="([^"]+)"',text):
                if url.startswith('#'):
                    self.assertIn(f'id="{url[1:]}"',text)
                else:
                    self.assertTrue((folder/url).is_file(),url)
