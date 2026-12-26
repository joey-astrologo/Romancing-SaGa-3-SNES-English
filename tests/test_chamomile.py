import re
import unittest
from tools import chamomile_report as report


class Chamomile(unittest.TestCase):
    def test_report(self):
        page=report.render()
        self.assertEqual(page,(report.root/'index.html').read_text())
        self.assertEqual(page.count('<img '),16)
        for url in re.findall(r'(?:href|src)="([^"]+)"',page):
            if url.startswith('#'):
                self.assertIn(f'id="{url[1:]}"',page)
            else:
                self.assertTrue((report.root/url).is_file(),url)
