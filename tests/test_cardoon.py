import unittest
import re
import json
from tools import cardoon as u,cardoon_stage as stage,cardoon_report as report


class Cardoon(unittest.TestCase):
    def test_rebuild(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_palace(self):
        for f in ('field.tsv','boss.tsv','screens.z','t24617.png','w24616.bin'):
            a,b=[(layer.FINAL/'routes/narcissus/third'/f).read_bytes()for layer in (u.parent,u)]
            self.assertEqual(a,b)

    def test_scope(self):
        old=u.parent.read()
        new=u.read()
        spans=u.combat.edits(old)
        self.assertEqual(new,u.combat.b.d.yew.join(old,old,spans))
        self.assertEqual(old[0x410000:0x413c00],new[0x410000:0x413c00])
        self.assertEqual(stage.entries(),[])

    def test_thomas(self):
        self.assertEqual(u.combat.extended(u.FINAL/'extended',u.read()),(66609,60))
        a,b=[(layer.FINAL/'repair/long/field.tsv').read_bytes()for layer in (u.parent,u)]
        self.assertEqual(u.r.sha(a),u.r.sha(b))

    def test_report(self):
        self.assertEqual(report.render(),(u.ROOT/'index.html').read_text())
        self.assertEqual(report.render().count('<img '),10)
        for p in [u.ROOT,u.FINAL/'battle']:
            page=(p/'index.html').read_text()
            for url in re.findall(r'(?:href|src)="([^"]+)"',page):
                if url.startswith('#'):
                    self.assertIn(f'id="{url[1:]}"',page)
                else:
                    self.assertTrue((p/url).is_file(),url)
