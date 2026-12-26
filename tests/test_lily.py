import unittest
import re
import json
from tools import lily as u,lily_stage as stage,lily_report as report


class Lily(unittest.TestCase):
    def test_rebuild(self):
        self.assertEqual(u.read(),u.build())
        self.assertEqual(stage.thomas_check(dict(frames=137415,other_ram=2137)),dict(frames=137415,other_ram=2191))
        self.assertEqual(json.loads(json.dumps(stage.combat.verify(u.FINAL/'battle',u.build('battle'),u.read()))),
                         report.evidence())

    def test_held_b4a(self):
        base,trial=[m.FINAL/'routes/narcissus/third'for m in (u.parent,u)]
        self.assertEqual((base/'screens.z').read_bytes(),(trial/'screens.z').read_bytes())
        def changes(file,column):
            a,b=[(d/file).read_bytes().splitlines()for d in (base,trial)]
            self.assertEqual(len(a),len(b))
            changed=[]
            for x,y in zip(a,b):
                if x!=y:
                    q,v=x.split(),y.split()
                    self.assertEqual(q[:column]+q[column+1:],v[:column]+v[column+1:])
                    changed.append(int(q[0]))
            return changed
        self.assertEqual(changes('boss.tsv',4),[24486,24497,24568])
        self.assertEqual(len(changes('field.tsv',13)),113)

    def test_scope(self):
        old=u.parent.read()
        new=u.read()
        slot=u.town.f.slot
        self.assertEqual({k for k in range(3072)if old[slot(k):slot(k)+5]!=new[slot(k):slot(k)+5]},
                         set(u.town.LINES))
        self.assertEqual(len(u.layers()[0]['marks']),447)
        self.assertEqual(len(stage.entries()[0]['records']),14)
        self.assertEqual(u.build(0x6fb),u.combat.apply(old))
        self.assertEqual(u.combat.apply(u.build('battle')),new)
        self.assertEqual(u.town.f.batch.width(u.town.PAGES[46694][0][1]),149)

    def test_report(self):
        self.assertEqual(report.render(),(u.ROOT/'index.html').read_text())
        self.assertEqual(report.render().count('<img '),16)
        for p in [u.ROOT,u.FINAL/'ryblov',u.FINAL/'battle']:
            page=(p/'index.html').read_text()
            for url in re.findall(r'(?:href|src)="([^"]+)"',page):
                if url.startswith('#'):
                    self.assertIn(f'id="{url[1:]}"',page)
                else:
                    self.assertTrue((p/url).is_file(),url)
