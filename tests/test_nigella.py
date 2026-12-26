import json
import re
import unittest

from tools import gon_run, nigella as n, nigella_report as report, nigella_stage as stage


class Nigella(unittest.TestCase):
    def test_replay(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_controller(self):
        tape=gon_run.inputs()
        self.assertEqual(tape[:gon_run.ENTRY],stage.foxglove_check.u.inputs('walk')[1][:gon_run.ENTRY])
        self.assertEqual(tape[159088:159148],bytes([23])*60)
        self.assertEqual(tape[160585:160681],bytes([22])*96)
        for code in (22,23):
            key=gon_run.decode(code)
            self.assertEqual([i for i in range(12)if i==key],[1,code-16])
        self.assertIsNone(gon_run.decode(255))
        with self.assertRaises(ValueError):
            gon_run.decode(24)

    def test_scope(self):
        base,image=n.a.read(),n.read()
        changed={k for k in range(3072)if image[n.a.f.slot(k):n.a.f.slot(k)+5]!=base[n.a.f.slot(k):n.a.f.slot(k)+5]}
        self.assertEqual(changed,{0x54f,0x550,0x551,0x554,0x444,0x445,0x446,0x447,0x449,0x44a,0x44e,0x450})
        layer=n.layer(base)
        self.assertEqual(len(set(layer['marks'])),702)
        for old in n.a.fields():
            self.assertTrue(set(old['events']).isdisjoint(changed))
        for addr,data in layer['edits']:
            self.assertEqual(image[addr:addr+len(data)],data)

    def test_report(self):
        page=report.render()
        self.assertEqual(page,(n.ROOT/'index.html').read_text())
        self.assertEqual(page.count('<img '),40)
        for url in re.findall(r'(?:href|src)="([^"]+)"',page):
            if url.startswith('#'):
                self.assertIn(f'id="{url[1:]}"',page)
            else:
                self.assertTrue((n.ROOT/url).is_file(),url)
