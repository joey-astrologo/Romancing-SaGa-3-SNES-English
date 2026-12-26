import json
import re
import unittest
from tools import jonquil as j, jonquil_stage as stage, jonquil_report as report


class Jonquil(unittest.TestCase):
    def test_verified(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_gallery(self):
        self.assertEqual(report.render(),(j.ROOT/'index.html').read_text())
        for path in (j.FINAL/'speech',j.gate.ROOT,j.gate.ROOT/'products'):
            for url in re.findall(r'(?:href|src)="([^"]+)"',(path/'index.html').read_text()):
                if not url.startswith('#'):
                    self.assertTrue((path/url.split('#')[0]).is_file(),url)

    def test_release(self):
        dest=stage.patch.latest.DEST
        rom=(dest/'RS3-English-Jonquil-ExHiROM.sfc').read_bytes()
        patch=(dest/'RS3-JP-v1.1-to-English-Jonquil-ExHiROM.ips').read_bytes()
        self.assertEqual(rom,j.read())
        self.assertEqual(j.r.sha(patch),j.IPS)
        self.assertEqual(stage.patch.apply(j.r.rom_bytes(),patch),rom)

    def test_dormant_scripts(self):
        def table(root):
            return (root/'safety/routing/selector/lookups.tsv').read_text().splitlines()
        a,b=table(j.s.FINAL),table(j.FINAL)
        self.assertEqual(len(a),3072)
        self.assertEqual(len(a),len(b))
        self.assertEqual([i for i in range(len(a))if a[i]!=b[i]],[0x915])
        self.assertEqual(b[0x915].split()[1],'4D')
        active=stage.entries()[0]
        self.assertEqual(len(set(active['records'])),21)
        self.assertEqual([n for n in active['events']if b[n].split()[1]=='FC'],sorted(j.gate.OFFSETS))
        self.assertEqual(j.fight.verify(j.FINAL/'outpost',j.read())['restored'],142578)

    def test_marker_delta(self):
        def active(root):
            tail=(root/'bank/routes.bin').read_bytes()[-65536:]
            return {i+0x4d0000 for i,v in enumerate(tail)if v==49}
        old,new=map(active,(j.s.FINAL,j.FINAL))
        self.assertEqual((len(old),len(new)),(3676,4307))
        self.assertLess(old,new)
        self.assertEqual(new-old,set(j.gate.event(j.s.read())['marks']))
        for bank in ('markers','markers43','markers44','markers53'):
            path='safety/routing/'+bank+'/routes.bin'
            self.assertEqual((j.FINAL/path).read_bytes(),(j.s.FINAL/path).read_bytes())
