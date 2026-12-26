import json
import unittest
from tools import primrose as p, primrose_report as report, primrose_stage as stage


class Primrose(unittest.TestCase):
    def test_complete_trial(self):
        self.assertEqual(stage.verify(),report.evidence())
        self.assertEqual(report.render(),(p.ROOT/'index.html').read_text())

    def test_private_files(self):
        source=p.r.rom_bytes()
        root=stage.patch.latest.DEST
        rom=(root/'RS3-English-Primrose-ExHiROM.sfc').read_bytes()
        patch=(root/'RS3-JP-v1.1-to-English-Primrose-ExHiROM.ips').read_bytes()
        self.assertEqual(p.r.sha(patch),stage.PATCH)
        self.assertEqual(rom,p.read())
        self.assertEqual(stage.patch.apply(source,patch),rom)

    def test_all_new_marks(self):
        prior=p.l.FINAL/'safety/routing/markers53/routes.bin'
        now=p.FINAL/'safety/routing/markers53/routes.bin'
        before,after=prior.read_bytes(),now.read_bytes()
        self.assertEqual(len(before),len(after))
        delta={0x550000+i-65536-32769-1 for i,(a,b) in enumerate(zip(before,after)) if a!=b}
        workshop,help_text=p.fields()[-2:]
        self.assertEqual(len(delta),986+165)
        self.assertEqual(delta,set(workshop['marks']+help_text['marks']))
        self.assertTrue(all(before[i:i+1]==b'0' and after[i:i+1]==b'1'
                            for i in (65536+32769+(pc&65535)+1 for pc in delta)))

    def test_disjoint_commands(self):
        control=p.encounter_parent()
        self.assertEqual(p.n.apply(control),p.read())
        self.assertEqual(p.n.apply(p.l.read()),(p.n.ROOT/'lobelia/test.sfc').read_bytes())
        pairs=json.loads((p.FINAL/'battle/results.json').read_text())['groups']
        self.assertEqual(sum(len(v['shots'])for v in pairs.values()),15)
