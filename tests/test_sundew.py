import json
import re
import unittest
from tools import sundew as t, sundew_stage as stage, sundew_report as report


class Sundew(unittest.TestCase):
    def test_recaptured(self):
        actual=stage.verify()
        self.assertEqual(json.loads(json.dumps(actual)),report.evidence())
        self.assertEqual(report.render(),(t.ROOT/'index.html').read_text())

    def test_gallery(self):
        from tools import marigold_report as held
        for path in (t.FINAL/'story',t.FINAL/'dream',t.m.ROOT):
            page=(path/'index.html').read_text()
            for url in re.findall(r'(?:href|src)="([^"]+)"',page):
                self.assertTrue((path/url.split('#')[0]).is_file(),url)
        self.assertEqual((t.m.ROOT/'index.html').read_text(),held.render())

    def test_release(self):
        dest=stage.patch.latest.DEST
        image=(dest/'RS3-English-Sundew-ExHiROM.sfc').read_bytes()
        patch=(dest/'RS3-JP-v1.1-to-English-Sundew-ExHiROM.ips').read_bytes()
        self.assertEqual(image,t.read())
        self.assertEqual(t.r.sha(patch),t.IPS)
        self.assertEqual(stage.patch.apply(t.r.rom_bytes(),patch),image)

    def test_selector_delta(self):
        def table(d):
            return (d/'safety/routing/selector/lookups.tsv').read_text().splitlines()
        old,new=table(t.v.FINAL),table(t.FINAL)
        self.assertEqual(len(old),len(new))
        ids={i for i,(a,b) in enumerate(zip(old,new))if a!=b}
        self.assertEqual(len(ids),22)
        self.assertEqual(ids,{i for row in stage.entries()for i in row['events']})
        self.assertTrue(all(new[i].split()[1]=='4D' for i in ids))
        self.assertEqual(len({i for row in stage.entries() for i in row['records']}),33)
        t.v.repair.selector(new)

    def test_repaired_opening(self):
        ref=t.v.repair.ROOT/'long'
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
        after,before=active(t.FINAL/'repair'),active(t.v.FINAL)
        self.assertEqual((len(before),len(after)),(2567,3676))
        self.assertLess(before,after)
        self.assertEqual(after-before,{pc for item in t.fields()[-2:] for pc in item['marks']})
        for bank in ('markers','markers43','markers44','markers53'):
            path='safety/routing/'+bank+'/routes.bin'
            self.assertEqual((t.FINAL/path).read_bytes(),(t.v.FINAL/path).read_bytes())
