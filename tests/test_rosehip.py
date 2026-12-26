import json
import re
import unittest
from tools import rosehip as t, rosehip_stage as stage, rosehip_report as report


class Rosehip(unittest.TestCase):
    def test_recaptured(self):
        actual=stage.verify()
        self.assertEqual(json.loads(json.dumps(actual)),report.evidence())
        self.assertEqual(report.render(),(t.ROOT/'index.html').read_text())

    def test_battle_links(self):
        root=t.FINAL/'battle'
        page=(root/'index.html').read_text()
        self.assertEqual(page,t.fight.gallery(json.loads((root/'results.json').read_text()),root))
        for path in re.findall(r'(?:href|src)="([^"]+)"',page):
            self.assertTrue((root/path).is_file(),path)

    def test_release(self):
        dest=stage.patch.latest.DEST
        image=(dest/'RS3-English-Rosehip-ExHiROM.sfc').read_bytes()
        patch=(dest/'RS3-JP-v1.1-to-English-Rosehip-ExHiROM.ips').read_bytes()
        self.assertEqual(image,t.read())
        self.assertEqual(t.r.sha(patch),stage.PATCH)
        self.assertEqual(stage.patch.apply(t.r.rom_bytes(),patch),image)

    def test_selector_delta(self):
        def table(d):
            return (d/'safety/routing/selector/lookups.tsv').read_text().splitlines()
        old,new=table(t.p.FINAL),table(t.FINAL)
        self.assertEqual(len(old),len(new))
        self.assertEqual(old[0x510],'510\t42\t6CEE\t6F82\t1')
        self.assertEqual(new[0x510].split()[1:3],['4D','7968'])
        ids={i for i,(a,b)in enumerate(zip(old,new))if a!=b}
        self.assertEqual(len(ids),18)
        self.assertEqual(ids,{i for row in stage.entries()for i in row['events']})
        self.assertEqual(old[0x5f4],new[0x5f4])
        self.assertEqual(old[0x50a],new[0x50a])

    def test_markers(self):
        bank=(t.FINAL/'bank/routes.bin').read_bytes()[-65536:]
        info=t.order.event(t.q.build(t.p.read()))
        self.assertEqual(len(info['marks']),706)
        self.assertEqual({i+0x4d0000 for i,v in enumerate(bank)if v==49},set(info['marks']))
        self.assertIn(64550,t.order.SOURCES)
        old=t.p.FINAL/'safety/routing/markers53/routes.bin'
        new=t.FINAL/'safety/routing/markers53/routes.bin'
        self.assertEqual(new.read_bytes().count(b'1')-old.read_bytes().count(b'1'),189)
