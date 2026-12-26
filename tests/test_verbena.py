import json
import re
import unittest
from tools import verbena as t, verbena_stage as stage, verbena_report as report


class Verbena(unittest.TestCase):
    def test_recaptured(self):
        actual=stage.verify()
        self.assertEqual(json.loads(json.dumps(actual)),report.evidence())
        self.assertEqual(report.render(),(t.ROOT/'index.html').read_text())

    def test_battle_links(self):
        root=t.FINAL/'battle'
        page=(root/'index.html').read_text()
        self.assertEqual(page,stage.battle_page())
        for path in re.findall(r'(?:href|src)="([^"]+)"',page):
            self.assertTrue((root/path).is_file(),path)

    def test_release(self):
        dest=stage.patch.latest.DEST
        image=(dest/'RS3-English-Verbena-ExHiROM.sfc').read_bytes()
        patch=(dest/'RS3-JP-v1.1-to-English-Verbena-ExHiROM.ips').read_bytes()
        self.assertEqual(image,t.read())
        self.assertEqual(t.r.sha(patch),stage.PATCH)
        self.assertEqual(stage.patch.apply(t.r.rom_bytes(),patch),image)

    def test_selector_delta(self):
        def table(d):
            return (d/'safety/routing/selector/lookups.tsv').read_text().splitlines()
        old,new=table(t.prev.FINAL),table(t.FINAL)
        self.assertEqual(len(old),len(new))
        ids={i for i,(a,b) in enumerate(zip(old,new))if a!=b}
        self.assertEqual(len(ids),10)
        self.assertEqual(ids,{i for row in stage.entries()for i in row['events']})
        self.assertTrue(all(new[i].split()[1]=='4D' for i in ids))
        self.assertEqual(len({i for row in stage.entries() for i in row['records']}),17)
        t.repair.selector(new)

    def test_repaired_opening(self):
        ref=t.repair.ROOT/'long'
        route=t.FINAL/'repair/long'
        self.assertEqual((route/'field.tsv').read_bytes(),(ref/'field.tsv').read_bytes())
        for tick in (114405,121858,123432,137415):
            picture=f't{tick}.png'
            self.assertEqual((route/picture).read_bytes(),(ref/picture).read_bytes())
            if tick!=123432:
                self.assertEqual((route/picture).read_bytes(),(t.r.WORK/'cumin/home/thomas'/picture).read_bytes())

    def test_markers(self):
        def active(d):
            bank=(d/('probe'if d.name=='repair'else'bank')/'routes.bin').read_bytes()[-65536:]
            return {i+0x4d0000 for i,v in enumerate(bank)if v==49}
        after,before=active(t.FINAL/'repair'),active(t.prev.FINAL)
        self.assertEqual((len(before),len(after)),(1331,2567))
        self.assertLess(before,after)
        self.assertEqual(after-before,{pc for item in t.fields()[-2:] for pc in item['marks']})
        for bank in ('markers','markers43','markers44','markers53'):
            path='safety/routing/'+bank+'/routes.bin'
            self.assertEqual((t.FINAL/path).read_bytes(),(t.prev.FINAL/path).read_bytes())
